"""CryptoETF API adapter for US spot Bitcoin ETF flows.

Free-plan scope is personal, non-commercial research only. The app must remain
private; public display requires an appropriate plan and visible attribution.
No scraping or website automation is used.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
import math
from typing import Any

import pandas as pd
import requests

BASE_URL = "https://api.cryptoetf.today/v1"
SOURCE_NAME = "CryptoETF API"
FLOW_PATH = "/flows/btc/funds"
FUNDS_PATH = "/funds?asset=btc"
TIMEOUT_SECONDS = 15


class CryptoETFDataError(RuntimeError):
    """Raised when CryptoETF data cannot be safely retrieved or normalized."""


@dataclass(frozen=True)
class CryptoETFFlowSnapshot:
    flows: pd.DataFrame
    funds: pd.DataFrame
    fund_assets: pd.DataFrame
    total_net_assets_usd_m: float | None
    assets_as_of: date | None
    provider_updated_at: datetime | None
    retrieved_at: datetime
    history_window_days: int
    source: str = SOURCE_NAME
    source_endpoint: str = f"{BASE_URL}{FLOW_PATH}"


def _provider_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise CryptoETFDataError("Provider updatedAt must be an ISO-8601 string.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CryptoETFDataError("Provider returned an invalid updatedAt timestamp.") from exc
    if parsed.tzinfo is None:
        raise CryptoETFDataError("Provider updatedAt timestamp must include a timezone.")
    return parsed.astimezone(timezone.utc)


def _number(value: Any, field: str, *, nullable: bool = True) -> float | None:
    if value is None:
        if nullable:
            return None
        raise CryptoETFDataError(f"Provider omitted required numeric field {field}.")
    if isinstance(value, bool):
        raise CryptoETFDataError(f"Provider returned a boolean for {field}.")
    try:
        parsed = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CryptoETFDataError(f"Provider returned a non-numeric {field}.") from exc
    if not math.isfinite(parsed):
        raise CryptoETFDataError(f"Provider returned a non-finite {field}.")
    return parsed


def _get_json(session: requests.Session, api_key: str, path: str) -> dict[str, Any]:
    try:
        response = session.get(
            f"{BASE_URL}{path}",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise CryptoETFDataError(f"CryptoETF request failed for {path}: {exc}") from exc
    except ValueError as exc:
        raise CryptoETFDataError(f"CryptoETF returned invalid JSON for {path}.") from exc
    if not isinstance(payload, dict):
        raise CryptoETFDataError(f"CryptoETF response for {path} must be a JSON object.")
    return payload


def fetch_btc_etf_flows(
    api_key: str,
    session: requests.Session | None = None,
) -> CryptoETFFlowSnapshot:
    """Fetch the last 30 days of daily BTC ETF flows and current fund AUM.

    Provider values are USD millions. Null remains missing; reported zero remains
    zero. Rows represent provider reporting/trading dates; missing calendar dates
    are not synthesized or interpreted as zero-flow days.
    """
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("A non-empty CryptoETF API key is required.")
    client = session or requests.Session()
    flow_payload = _get_json(client, api_key.strip(), FLOW_PATH)

    days = flow_payload.get("days")
    if not isinstance(days, list) or not days:
        raise CryptoETFDataError("CryptoETF returned no BTC ETF flow history.")
    window_days = flow_payload.get("windowDays")
    if not isinstance(window_days, int) or isinstance(window_days, bool) or window_days <= 0:
        raise CryptoETFDataError("CryptoETF returned an invalid history window.")

    flow_rows: list[dict[str, Any]] = []
    fund_rows: list[dict[str, Any]] = []
    seen_dates: set[date] = set()
    for index, item in enumerate(days):
        if not isinstance(item, dict):
            raise CryptoETFDataError(f"Malformed BTC ETF flow row at index {index}.")
        try:
            observation_date = date.fromisoformat(item["date"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CryptoETFDataError(f"Invalid observation date at row {index}.") from exc
        if observation_date in seen_dates:
            raise CryptoETFDataError(f"Duplicate BTC ETF flow date: {observation_date}.")
        seen_dates.add(observation_date)

        total = _number(item.get("totalUsdM"), "totalUsdM")
        flow_rows.append({"date": observation_date, "total_net_flow_usd_m": total})

        funds = item.get("funds")
        if not isinstance(funds, list):
            raise CryptoETFDataError(f"Missing fund breakdown at row {index}.")
        seen_tickers: set[str] = set()
        for fund in funds:
            if not isinstance(fund, dict):
                raise CryptoETFDataError(f"Malformed fund record at row {index}.")
            ticker = fund.get("ticker")
            issuer = fund.get("issuer")
            if not isinstance(ticker, str) or not ticker.strip():
                raise CryptoETFDataError(f"Missing ETF ticker at row {index}.")
            if ticker in seen_tickers:
                raise CryptoETFDataError(f"Duplicate ETF ticker {ticker} on {observation_date}.")
            seen_tickers.add(ticker)
            if issuer is not None and not isinstance(issuer, str):
                raise CryptoETFDataError(f"Invalid issuer for {ticker}.")
            fund_rows.append({
                "date": observation_date,
                "ticker": ticker,
                "issuer": issuer,
                "net_flow_usd_m": _number(fund.get("netFlowUsdM"), f"{ticker}.netFlowUsdM"),
            })

    flows = pd.DataFrame(flow_rows).sort_values("date").reset_index(drop=True)
    fund_flows = pd.DataFrame(
        fund_rows, columns=["date", "ticker", "issuer", "net_flow_usd_m"]
    ).sort_values(["date", "ticker"]).reset_index(drop=True)

    # AUM is a current snapshot, not a historical daily series. Keep it separate.
    funds_payload = _get_json(client, api_key.strip(), FUNDS_PATH)
    assets = funds_payload.get("assets")
    fund_directory = funds_payload.get("funds")
    if not isinstance(assets, list) or not isinstance(fund_directory, list):
        raise CryptoETFDataError("CryptoETF returned a malformed fund/AUM response.")
    btc_assets = [row for row in assets if isinstance(row, dict) and row.get("symbol") == "BTC"]
    total_assets: float | None = None
    assets_as_of: date | None = None
    if btc_assets:
        total_assets = _number(btc_assets[0].get("totalNetAssetsUsdM"), "totalNetAssetsUsdM")
        raw_assets_date = btc_assets[0].get("date")
        if raw_assets_date is not None:
            try:
                assets_as_of = date.fromisoformat(raw_assets_date)
            except (TypeError, ValueError) as exc:
                raise CryptoETFDataError("CryptoETF returned an invalid BTC AUM date.") from exc

    current_funds = []
    seen_tickers = set()
    for row in fund_directory:
        if not isinstance(row, dict) or row.get("asset") not in (None, "bitcoin", "btc", "BTC"):
            continue
        ticker = row.get("ticker")
        if not isinstance(ticker, str) or not ticker.strip() or ticker in seen_tickers:
            raise CryptoETFDataError("CryptoETF returned an invalid or duplicate BTC fund ticker.")
        seen_tickers.add(ticker)
        current_funds.append({
            "ticker": ticker,
            "name": row.get("name"),
            "issuer": row.get("issuer"),
            "net_assets_usd_m": _number(row.get("netAssetsUsdM"), f"{ticker}.netAssetsUsdM"),
            "coins_held": _number(row.get("coinsHeld"), f"{ticker}.coinsHeld"),
            "net_assets_date": row.get("netAssetsDate"),
        })

    return CryptoETFFlowSnapshot(
        flows=flows,
        funds=fund_flows,
        fund_assets=pd.DataFrame(current_funds),
        total_net_assets_usd_m=total_assets,
        assets_as_of=assets_as_of,
        provider_updated_at=_provider_datetime(flow_payload.get("updatedAt")),
        retrieved_at=datetime.now(timezone.utc),
        history_window_days=window_days,
    )
