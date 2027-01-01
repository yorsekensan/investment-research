"""Public mempool.space Bitcoin mining metrics adapter.

Provides historical network hashrate and difficulty from the public REST API.
All timestamps are normalized to UTC; provider observations are not forward-filled.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd
import requests

BASE_URL = "https://mempool.space/api/v1/mining/hashrate"
TIMEOUT_SECONDS = 20
WINDOWS = ("1m", "3m", "6m", "1y", "2y", "3y")


class MempoolMiningError(RuntimeError):
    """Raised when the public mining endpoint cannot be safely interpreted."""


@dataclass(frozen=True)
class MempoolMiningSnapshot:
    data: pd.DataFrame
    difficulty: pd.DataFrame
    current_hashrate_hs: float | None
    current_difficulty: float | None
    retrieved_at: datetime
    source: str = "mempool.space REST API"


def _finite_number(value: Any, field: str, *, nullable: bool = True) -> float | None:
    if value is None and nullable:
        return None
    if isinstance(value, bool):
        raise MempoolMiningError(f"Invalid boolean value for {field}.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise MempoolMiningError(f"Invalid numeric value for {field}.") from exc
    if not np.isfinite(number) or number < 0:
        raise MempoolMiningError(f"Non-finite or negative value for {field}.")
    return number


def _timestamp(value: Any, field: str) -> pd.Timestamp:
    try:
        parsed = pd.to_datetime(value, unit="s", utc=True, errors="raise")
    except (TypeError, ValueError, OverflowError) as exc:
        raise MempoolMiningError(f"Invalid Unix timestamp for {field}.") from exc
    return parsed


def fetch_mining_snapshot(
    window: str = "1y",
    session: requests.Session | None = None,
) -> MempoolMiningSnapshot:
    if window not in WINDOWS:
        raise ValueError(f"window must be one of {WINDOWS}.")
    client = session or requests.Session()
    try:
        response = client.get(f"{BASE_URL}/{window}", timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise MempoolMiningError(f"mempool.space request failed: {exc}") from exc
    except ValueError as exc:
        raise MempoolMiningError("mempool.space returned invalid JSON.") from exc
    if not isinstance(payload, dict):
        raise MempoolMiningError("mempool.space response must be a JSON object.")

    hashrates = payload.get("hashrates")
    difficulties = payload.get("difficulty")
    if not isinstance(hashrates, list) or not hashrates:
        raise MempoolMiningError("No historical hashrate observations returned.")
    if not isinstance(difficulties, list):
        raise MempoolMiningError("Difficulty history is missing or malformed.")

    hash_rows = []
    for index, row in enumerate(hashrates):
        if not isinstance(row, dict) or "timestamp" not in row:
            raise MempoolMiningError(f"Malformed hashrate row {index}.")
        hash_rows.append({
            "time": _timestamp(row["timestamp"], f"hashrates[{index}].timestamp"),
            "HashRate": _finite_number(row.get("avgHashrate"), f"hashrates[{index}].avgHashrate", nullable=False),
        })
    data = pd.DataFrame(hash_rows).sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise MempoolMiningError("Duplicate hashrate observation timestamps.")

    diff_rows = []
    for index, row in enumerate(difficulties):
        if not isinstance(row, dict):
            raise MempoolMiningError(f"Malformed difficulty row {index}.")
        # mempool.space difficulty observations use `time`; accept `timestamp`
        # as a compatibility alias for older/provider-variant payloads.
        observed_at = row.get("time", row.get("timestamp"))
        if observed_at is None:
            raise MempoolMiningError(f"Difficulty row {index} has no time field.")
        diff_rows.append({
            "time": _timestamp(observed_at, f"difficulty[{index}].time"),
            "difficulty": _finite_number(row.get("difficulty"), f"difficulty[{index}].difficulty", nullable=False),
            "height": row.get("height"),
        })
    difficulty = pd.DataFrame(diff_rows, columns=["time", "difficulty", "height"])
    if not difficulty.empty:
        difficulty = difficulty.sort_values("time").reset_index(drop=True)
        if difficulty["time"].duplicated().any():
            raise MempoolMiningError("Duplicate difficulty observation timestamps.")

    return MempoolMiningSnapshot(
        data=data,
        difficulty=difficulty,
        current_hashrate_hs=_finite_number(payload.get("currentHashrate"), "currentHashrate"),
        current_difficulty=_finite_number(payload.get("currentDifficulty"), "currentDifficulty"),
        retrieved_at=datetime.now(timezone.utc),
    )
