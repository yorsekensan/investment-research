"""SoSoValue free-tier adapter for aggregated US spot BTC ETF flows."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
import time
from typing import Any
import numpy as np
import pandas as pd
import requests

BASE_URL = "https://openapi.sosovalue.com/openapi/v1"
SOURCE_NAME = "SoSoValue API"
MAX_LIMIT = 300
NUMERIC_FIELDS = ("total_net_inflow", "total_value_traded", "total_net_assets", "cum_net_inflow")

class ETFDataError(RuntimeError):
    """Raised when ETF data cannot be safely retrieved or normalized."""

@dataclass(frozen=True)
class ETFFlowSnapshot:
    data: pd.DataFrame
    symbol: str
    country_code: str
    currency: str
    source: str
    source_endpoint: str
    retrieved_at: datetime
    requested_limit: int

def _request_json(session: requests.Session, api_key: str, params: dict[str, Any], timeout: float = 15.0) -> dict[str, Any]:
    url = f"{BASE_URL}/etfs/summary-history"
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = session.get(url, headers={"x-soso-api-key": api_key}, params=params, timeout=timeout)
            if response.status_code == 429 or response.status_code in (500, 502, 503, 504):
                retry_after = response.headers.get("Retry-After", "")
                delay = float(retry_after) if retry_after.replace(".", "", 1).isdigit() else attempt + 1
                if attempt < 2:
                    time.sleep(min(delay, 5.0))
                    continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ETFDataError("SoSoValue response must be a JSON object.")
            if payload.get("code") != 0:
                raise ETFDataError(f"SoSoValue API error {payload.get('code', 'unknown')}: {payload.get('message', 'provider error')}")
            return payload
        except ETFDataError:
            raise
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            if status is not None and status < 500 and status != 429:
                raise ETFDataError(f"SoSoValue rejected the request with HTTP {status}.") from exc
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise ETFDataError(f"SoSoValue request failed: {last_error}") from last_error

def _number(value: Any, field: str, row_index: int) -> float:
    if value is None:
        return np.nan
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ETFDataError(f"Non-numeric {field} at row {row_index}.") from exc
    if not np.isfinite(number):
        raise ETFDataError(f"Non-finite {field} at row {row_index}.")
    return number

def fetch_us_btc_etf_flows(api_key: str, limit: int = 30, session: requests.Session | None = None) -> ETFFlowSnapshot:
    """Fetch daily US BTC ETF aggregates. Free-plan history is rolling one month.

    The newest row may be unsettled on T+1; null values remain NaN, never zero.
    """
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("A non-empty SoSoValue API key is required.")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_LIMIT:
        raise ValueError(f"limit must be an integer from 1 to {MAX_LIMIT}.")
    client = session or requests.Session()
    payload = _request_json(client, api_key.strip(), {"symbol": "BTC", "country_code": "US", "limit": limit})
    rows = payload.get("data")
    if not isinstance(rows, list) or not rows:
        raise ETFDataError("SoSoValue returned no US BTC ETF flow observations.")
    normalized = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or not row.get("date"):
            raise ETFDataError(f"Malformed ETF flow row at index {index}.")
        try:
            date = pd.to_datetime(row["date"], format="%Y-%m-%d", errors="raise")
        except (TypeError, ValueError) as exc:
            raise ETFDataError(f"Invalid ETF observation date at row {index}.") from exc
        item = {"date": date}
        for field in NUMERIC_FIELDS:
            if field not in row:
                raise ETFDataError(f"Provider omitted required field {field} at row {index}.")
            item[field] = _number(row[field], field, index)
        normalized.append(item)
    data = pd.DataFrame(normalized).sort_values("date").reset_index(drop=True)
    if data["date"].duplicated().any():
        raise ETFDataError("Duplicate ETF observation dates returned by SoSoValue.")
    if (data["total_value_traded"].dropna() < 0).any() or (data["total_net_assets"].dropna() < 0).any():
        raise ETFDataError("Negative ETF trading value or net assets returned by provider.")
    return ETFFlowSnapshot(data, "BTC", "US", "USD", SOURCE_NAME, f"{BASE_URL}/etfs/summary-history", datetime.now(timezone.utc), limit)
