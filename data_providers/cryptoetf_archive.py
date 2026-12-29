"""Read the private CryptoETF historical archive from GitHub.

The archive repository is private and is accessed with a short-lived
GitHub App installation token. Only CryptoETF JSONL records are parsed.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from io import BytesIO
import json
from pathlib import PurePosixPath
import tarfile
from typing import Any

import pandas as pd
import requests

OWNER = "yorsekensan"
REPOSITORY = "btc-intelligence-data"
BRANCH = "main"
ARCHIVE_URL = f"https://api.github.com/repos/{OWNER}/{REPOSITORY}/tarball/{BRANCH}"
TIMEOUT_SECONDS = 30
MAX_ARCHIVE_BYTES = 25 * 1024 * 1024
FLOW_PREFIX = "data/cryptoetf/btc_fund_flows/"
AUM_PREFIX = "data/cryptoetf/btc_fund_aum/"


class CryptoETFArchiveError(RuntimeError):
    """Raised when the private archive cannot be safely read or parsed."""


@dataclass(frozen=True)
class CryptoETFArchiveSnapshot:
    flows: pd.DataFrame
    funds: pd.DataFrame
    aum_history: pd.DataFrame
    flow_observation_count: int
    first_flow_date: date | None
    last_flow_date: date | None
    retrieved_at: datetime
    source: str = "Private GitHub archive / CryptoETF"


def _parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise CryptoETFArchiveError(f"Archive record is missing {field}.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CryptoETFArchiveError(f"Archive record has invalid {field}.") from exc
    if parsed.tzinfo is None:
        raise CryptoETFArchiveError(f"Archive {field} must include a timezone.")
    return parsed.astimezone(timezone.utc)


def _parse_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise CryptoETFArchiveError(f"Archive record is missing {field}.")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise CryptoETFArchiveError(f"Archive record has invalid {field}.") from exc


def _finite_or_none(value: Any, field: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise CryptoETFArchiveError(f"Archive field {field} must be numeric or null.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise CryptoETFArchiveError(f"Archive field {field} must be numeric or null.") from exc
    import math
    if not math.isfinite(number):
        raise CryptoETFArchiveError(f"Archive field {field} must be finite.")
    return number


def _read_records(archive_bytes: bytes) -> list[dict[str, Any]]:
    if not archive_bytes or len(archive_bytes) > MAX_ARCHIVE_BYTES:
        raise CryptoETFArchiveError("Private archive download is empty or exceeds the 25 MiB safety limit.")
    records: list[dict[str, Any]] = []
    try:
        with tarfile.open(fileobj=BytesIO(archive_bytes), mode="r:gz") as bundle:
            for member in bundle.getmembers():
                path = PurePosixPath(member.name)
                relative = "/".join(path.parts[1:])
                if not (relative.startswith(FLOW_PREFIX) or relative.startswith(AUM_PREFIX)):
                    continue
                if not member.isfile() or not relative.endswith(".jsonl"):
                    continue
                if member.size > 5 * 1024 * 1024:
                    raise CryptoETFArchiveError("An archive JSONL file exceeds the 5 MiB safety limit.")
                stream = bundle.extractfile(member)
                if stream is None:
                    raise CryptoETFArchiveError("Could not read a JSONL archive member.")
                for line_number, raw_line in enumerate(stream, start=1):
                    if not raw_line.strip():
                        continue
                    try:
                        record = json.loads(raw_line.decode("utf-8"))
                    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                        raise CryptoETFArchiveError(
                            f"Invalid JSONL content in {relative}, line {line_number}."
                        ) from exc
                    if not isinstance(record, dict):
                        raise CryptoETFArchiveError("Archive JSONL records must be JSON objects.")
                    expected_dataset = (
                        "btc_fund_flows" if relative.startswith(FLOW_PREFIX) else "btc_fund_aum"
                    )
                    if record.get("source") != "cryptoetf" or record.get("dataset") != expected_dataset:
                        continue
                    records.append(record)
    except (tarfile.TarError, OSError) as exc:
        raise CryptoETFArchiveError("GitHub did not return a valid gzip tar archive.") from exc
    return records


def _latest_records(records: list[dict[str, Any]], dataset: str) -> list[dict[str, Any]]:
    latest: dict[date, tuple[datetime, dict[str, Any]]] = {}
    for record in records:
        if record.get("dataset") != dataset:
            continue
        record_date = _parse_date(record.get("record_date"), "record_date")
        retrieved_at = _parse_timestamp(record.get("retrieved_at_utc"), "retrieved_at_utc")
        previous = latest.get(record_date)
        if previous is None or retrieved_at > previous[0]:
            latest[record_date] = (retrieved_at, record)
    return [item[1] for _, item in sorted(latest.items(), key=lambda pair: pair[0])]


def parse_cryptoetf_archive(records: list[dict[str, Any]]) -> CryptoETFArchiveSnapshot:
    """Normalize archive records; latest retrieval wins for revised reporting dates."""
    flow_records = _latest_records(records, "btc_fund_flows")
    aum_records = _latest_records(records, "btc_fund_aum")

    flow_rows: list[dict[str, Any]] = []
    fund_rows: list[dict[str, Any]] = []
    for record in flow_records:
        record_date = _parse_date(record.get("record_date"), "record_date")
        payload = record.get("payload")
        if not isinstance(payload, dict):
            raise CryptoETFArchiveError("Flow archive record payload must be an object.")
        retrieved_at = _parse_timestamp(record.get("retrieved_at_utc"), "retrieved_at_utc")
        provider_updated = payload.get("provider_updated_at")
        provider_updated_at = (
            _parse_timestamp(provider_updated, "provider_updated_at")
            if provider_updated is not None else None
        )
        flow_rows.append({
            "date": record_date,
            "total_net_flow_usd_m": _finite_or_none(payload.get("total_usd_m"), "total_usd_m"),
            "retrieved_at": retrieved_at,
            "provider_updated_at": provider_updated_at,
        })
        funds = payload.get("funds")
        if not isinstance(funds, list):
            raise CryptoETFArchiveError("Flow archive record funds must be an array.")
        seen_tickers: set[str] = set()
        for fund in funds:
            if not isinstance(fund, dict):
                raise CryptoETFArchiveError("Fund archive rows must be objects.")
            ticker = fund.get("ticker")
            if not isinstance(ticker, str) or not ticker.strip() or ticker in seen_tickers:
                raise CryptoETFArchiveError("Fund archive ticker is missing or duplicated.")
            seen_tickers.add(ticker)
            issuer = fund.get("issuer")
            if issuer is not None and not isinstance(issuer, str):
                raise CryptoETFArchiveError(f"Invalid issuer for {ticker}.")
            fund_rows.append({
                "date": record_date,
                "ticker": ticker,
                "issuer": issuer,
                "net_flow_usd_m": _finite_or_none(
                    fund.get("net_flow_usd_m"), f"{ticker}.net_flow_usd_m"
                ),
                "retrieved_at": retrieved_at,
                "provider_updated_at": provider_updated_at,
            })

    aum_rows: list[dict[str, Any]] = []
    for record in aum_records:
        record_date = _parse_date(record.get("record_date"), "record_date")
        payload = record.get("payload")
        if not isinstance(payload, dict):
            raise CryptoETFArchiveError("AUM archive record payload must be an object.")
        retrieved_at = _parse_timestamp(record.get("retrieved_at_utc"), "retrieved_at_utc")
        aum_rows.append({
            "date": record_date,
            "total_net_assets_usd_m": _finite_or_none(
                payload.get("total_net_assets_usd_m"), "total_net_assets_usd_m"
            ),
            "coins_held": _finite_or_none(payload.get("coins_held"), "coins_held"),
            "supply_share_pct": _finite_or_none(payload.get("supply_share_pct"), "supply_share_pct"),
            "retrieved_at": retrieved_at,
            "provider_updated_at": (
                _parse_timestamp(payload["provider_updated_at"], "provider_updated_at")
                if payload.get("provider_updated_at") is not None else None
            ),
        })

    flows = pd.DataFrame(
        flow_rows,
        columns=["date", "total_net_flow_usd_m", "retrieved_at", "provider_updated_at"],
    ).sort_values("date").reset_index(drop=True)
    funds = pd.DataFrame(
        fund_rows,
        columns=["date", "ticker", "issuer", "net_flow_usd_m", "retrieved_at", "provider_updated_at"],
    ).sort_values(["date", "ticker"]).reset_index(drop=True)
    aum_history = pd.DataFrame(
        aum_rows,
        columns=[
            "date", "total_net_assets_usd_m", "coins_held", "supply_share_pct",
            "retrieved_at", "provider_updated_at",
        ],
    ).sort_values("date").reset_index(drop=True)

    retrieved_values = []
    for frame in (flows, aum_history):
        if not frame.empty:
            retrieved_values.extend(frame["retrieved_at"].dropna().tolist())
    retrieved_at = max(retrieved_values) if retrieved_values else datetime.now(timezone.utc)
    dates = flows["date"].tolist() if not flows.empty else []
    return CryptoETFArchiveSnapshot(
        flows=flows,
        funds=funds,
        aum_history=aum_history,
        flow_observation_count=len(flows),
        first_flow_date=min(dates) if dates else None,
        last_flow_date=max(dates) if dates else None,
        retrieved_at=retrieved_at,
    )


def fetch_private_cryptoetf_archive(
    github_token: str,
    session: requests.Session | None = None,
) -> CryptoETFArchiveSnapshot:
    """Download the private repo tarball using a read-only GitHub token."""
    if not isinstance(github_token, str) or not github_token.strip():
        raise ValueError("A non-empty read-only GitHub token is required.")
    client = session or requests.Session()
    try:
        response = client.get(
            ARCHIVE_URL,
            headers={
                "Authorization": f"Bearer {github_token.strip()}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        content = response.content
    except requests.RequestException as exc:
        raise CryptoETFArchiveError(
            "Could not read the private archive. Check token access and repository availability."
        ) from exc
    records = _read_records(content)
    return parse_cryptoetf_archive(records)


def merge_archive_with_live(live_snapshot, archive: CryptoETFArchiveSnapshot):
    """Merge archived history with live API data; live observations win on matching dates."""
    from dataclasses import replace

    live_flows = live_snapshot.flows.copy()
    live_funds = live_snapshot.funds.copy()
    archive_flows = archive.flows.drop(columns=["retrieved_at", "provider_updated_at"], errors="ignore")
    archive_funds = archive.funds.drop(columns=["retrieved_at", "provider_updated_at"], errors="ignore")

    flows = pd.concat([archive_flows, live_flows], ignore_index=True)
    flows = flows.drop_duplicates(subset=["date"], keep="last").sort_values("date").reset_index(drop=True)
    funds = pd.concat([archive_funds, live_funds], ignore_index=True)
    if not funds.empty:
        funds = funds.drop_duplicates(subset=["date", "ticker"], keep="last")
        funds = funds.sort_values(["date", "ticker"]).reset_index(drop=True)

    aum_history = archive.aum_history.copy()
    if live_snapshot.total_net_assets_usd_m is not None and live_snapshot.assets_as_of is not None:
        matching = (
            aum_history["date"] == live_snapshot.assets_as_of
            if not aum_history.empty else pd.Series(dtype=bool)
        )
        if not aum_history.empty and matching.any():
            # Refresh aggregate AUM metadata without discarding archived BTC/supply fields.
            index = aum_history.index[matching][0]
            aum_history.loc[index, "total_net_assets_usd_m"] = live_snapshot.total_net_assets_usd_m
            aum_history.loc[index, "retrieved_at"] = live_snapshot.retrieved_at
            aum_history.loc[index, "provider_updated_at"] = live_snapshot.provider_updated_at
        else:
            live_aum = pd.DataFrame([{
                "date": live_snapshot.assets_as_of,
                "total_net_assets_usd_m": live_snapshot.total_net_assets_usd_m,
                "coins_held": None,
                "supply_share_pct": None,
                "retrieved_at": live_snapshot.retrieved_at,
                "provider_updated_at": live_snapshot.provider_updated_at,
            }])
            aum_history = pd.concat([aum_history, live_aum], ignore_index=True)
        aum_history = aum_history.sort_values("date").reset_index(drop=True)

    return replace(
        live_snapshot,
        flows=flows,
        funds=funds,
        history_window_days=len(flows),
    ), aum_history
