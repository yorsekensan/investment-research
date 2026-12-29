"""Coin Metrics Community API adapter for daily BTC network metrics.

Only metrics explicitly verified as community-accessible for BTC are enabled.
The adapter never substitutes unavailable or paid-tier metrics.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import time
from typing import Any, Sequence

import numpy as np
import pandas as pd
import requests


BASE_URL = "https://community-api.coinmetrics.io/v4"
SOURCE_NAME = "Coin Metrics Community API"
ASSET = "btc"
FREQUENCY = "1d"
# Coverage reviewed 2026-12-29: both metrics are available to the community
# for BTC at daily frequency. Expand only after rechecking provider coverage.
SUPPORTED_BTC_METRICS = {
    "AdrActCnt": {
        "name": "Active Addresses",
        "unit": "addresses/day",
        "description": (
            "Count of unique addresses active as sender or recipient during "
            "the interval. It is not a count of unique people or entities."
        ),
    },
    "HashRate": {
        "name": "Mean Hash Rate",
        "unit": "hashes/second",
        "description": (
            "Mean rate at which miners solve hashes during the interval. "
            "A network-security/mining-activity measure, not a direct measure "
            "of miner profitability."
        ),
    },
}


class CoinMetricsDataError(RuntimeError):
    """Raised when Coin Metrics data cannot be safely retrieved or normalized."""


@dataclass(frozen=True)
class CoinMetricsSnapshot:
    data: pd.DataFrame
    asset: str
    metrics: tuple[str, ...]
    frequency: str
    source: str
    source_endpoint: str
    retrieved_at: datetime
    latest_observation_at: datetime


def _request_json(
    session: requests.Session,
    endpoint: str,
    params: dict[str, Any],
    timeout: float = 15.0,
) -> dict[str, Any]:
    url = f"{BASE_URL}{endpoint}"
    last_error: Exception | None = None

    for attempt in range(3):
        try:
            response = session.get(url, params=params, timeout=timeout)
            if response.status_code == 429 or response.status_code in (500, 502, 503, 504):
                retry_after = response.headers.get("Retry-After", "")
                delay = float(retry_after) if retry_after.replace(".", "", 1).isdigit() else attempt + 1
                if attempt < 2:
                    time.sleep(min(delay, 5.0))
                    continue
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise CoinMetricsDataError("Coin Metrics response must be a JSON object.")
            return payload
        except CoinMetricsDataError:
            raise
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            if status is not None and status < 500 and status != 429:
                raise CoinMetricsDataError(
                    f"Coin Metrics rejected the request with HTTP {status}."
                ) from exc
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)

    raise CoinMetricsDataError(
        f"Coin Metrics request failed for {endpoint}: {last_error}"
    ) from last_error


def fetch_btc_network_metrics(
    metrics: Sequence[str] = ("AdrActCnt", "HashRate"),
    limit: int = 365,
    start_time: str | None = None,
    end_time: str | None = None,
    session: requests.Session | None = None,
) -> CoinMetricsSnapshot:
    """Fetch verified daily BTC metrics from the no-key Community API.

    The API returns UTC observation timestamps. Null metric values remain NaN.
    The provider's latest observation timestamp is kept separate from retrieval
    time so consumers can assess reporting lag.
    """
    if isinstance(metrics, (str, bytes)) or not metrics:
        raise ValueError("metrics must be a non-empty sequence of supported metric names.")
    if not all(isinstance(metric, str) for metric in metrics):
        raise ValueError("Every metric name must be a string.")
    requested = tuple(dict.fromkeys(metrics))
    unknown = sorted(set(requested).difference(SUPPORTED_BTC_METRICS))
    if unknown:
        raise ValueError(f"Unsupported or unverified community metrics: {unknown}")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise ValueError("limit must be an integer from 1 to 1000.")

    start_utc = end_utc = None
    try:
        start_utc = pd.to_datetime(start_time, utc=True) if start_time else None
        end_utc = pd.to_datetime(end_time, utc=True) if end_time else None
    except (TypeError, ValueError) as exc:
        raise ValueError("start_time and end_time must be valid UTC-compatible timestamps.") from exc
    if start_utc is not None and end_utc is not None and start_utc > end_utc:
        raise ValueError("start_time must not be later than end_time.")

    params: dict[str, Any] = {
        "assets": ASSET,
        "metrics": ",".join(requested),
        "frequency": FREQUENCY,
        "limit_per_asset": limit,
        "paging_from": "end",
        "sort": "time",
    }
    if start_time:
        params["start_time"] = start_time
    if end_time:
        params["end_time"] = end_time

    client = session or requests.Session()
    payload = _request_json(
        client,
        "/timeseries/asset-metrics",
        params=params,
    )
    rows = payload.get("data")
    if not isinstance(rows, list) or not rows:
        raise CoinMetricsDataError("Coin Metrics returned no BTC daily metric observations.")

    normalized: list[dict[str, Any]] = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or not row.get("time"):
            raise CoinMetricsDataError(f"Malformed metric row at index {index}.")
        if str(row.get("asset", ASSET)).lower() != ASSET:
            raise CoinMetricsDataError(f"Unexpected asset in metric row {index}.")
        try:
            timestamp = pd.to_datetime(row["time"], utc=True, errors="raise")
        except (TypeError, ValueError) as exc:
            raise CoinMetricsDataError(f"Invalid observation timestamp at row {index}.") from exc

        item: dict[str, Any] = {"time": timestamp}
        for metric in requested:
            if metric not in row:
                raise CoinMetricsDataError(
                    f"Provider omitted {metric}; it may be unsupported for this asset/frequency."
                )
            raw_value = row[metric]
            if raw_value is None:
                item[metric] = np.nan
                continue
            try:
                value = float(raw_value)
            except (TypeError, ValueError, OverflowError) as exc:
                raise CoinMetricsDataError(
                    f"Non-numeric value for {metric} at row {index}."
                ) from exc
            if not np.isfinite(value):
                raise CoinMetricsDataError(
                    f"Non-finite value for {metric} at row {index}."
                )
            item[metric] = value
        normalized.append(item)

    data = pd.DataFrame(normalized).sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise CoinMetricsDataError("Duplicate observation timestamps returned by Coin Metrics.")
    if data.empty:
        raise CoinMetricsDataError("No usable observations after normalization.")

    latest = data["time"].iloc[-1].to_pydatetime()
    if latest.tzinfo is None:
        latest = latest.replace(tzinfo=timezone.utc)
    return CoinMetricsSnapshot(
        data=data,
        asset=ASSET,
        metrics=requested,
        frequency=FREQUENCY,
        source=SOURCE_NAME,
        source_endpoint=f"{BASE_URL}/timeseries/asset-metrics",
        retrieved_at=datetime.now(timezone.utc),
        latest_observation_at=latest,
    )
