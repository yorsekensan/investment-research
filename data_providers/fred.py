"""FRED API adapter for selected US macro series.

Use only after private, non-commercial app access is confirmed. The caller must
check series metadata for third-party copyright notes before displaying values.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import math
from typing import Any

import pandas as pd
import requests

BASE_URL = "https://api.stlouisfed.org/fred"
TIMEOUT_SECONDS = 15

SERIES = {
    "WALCL": {
        "label": "Federal Reserve total assets",
        "unit": "USD millions",
        "display_unit": "USD trillions",
        "frequency": "Weekly",
        "scale": 1_000_000,
        "description": "Total assets held by the Federal Reserve; weekly balance-sheet measure.",
    },
    "WRESBAL": {
        "label": "Reserve balances with Federal Reserve Banks",
        "unit": "USD millions",
        "display_unit": "USD trillions",
        "frequency": "Weekly",
        "scale": 1_000_000,
        "description": "Reserve balances held by depository institutions at Federal Reserve Banks.",
    },
    "DGS10": {
        "label": "10-year Treasury constant maturity rate",
        "unit": "Percent",
        "display_unit": "%",
        "frequency": "Daily",
        "scale": 1,
        "description": "Market yield on the 10-year US Treasury constant maturity security.",
    },
    "DTWEXBGS": {
        "label": "Trade-weighted US dollar index (broad)",
        "unit": "Index (Jan 2006=100)",
        "display_unit": "Index",
        "frequency": "Daily",
        "scale": 1,
        "description": "Nominal broad trade-weighted US dollar index.",
    },
}


class FREDDataError(RuntimeError):
    """Raised when FRED data cannot be retrieved or safely interpreted."""


@dataclass(frozen=True)
class FREDSeries:
    series_id: str
    label: str
    unit: str
    display_unit: str
    frequency: str
    description: str
    data: pd.DataFrame
    retrieved_at: datetime


def _get_json(session: requests.Session, path: str, params: dict[str, Any]) -> dict[str, Any]:
    try:
        response = session.get(f"{BASE_URL}/{path}", params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise FREDDataError(f"FRED request failed for {path}: {exc}") from exc
    except ValueError as exc:
        raise FREDDataError(f"FRED returned invalid JSON for {path}.") from exc
    if not isinstance(payload, dict):
        raise FREDDataError(f"FRED returned an unexpected response for {path}.")
    if "error_code" in payload:
        raise FREDDataError(f"FRED API error {payload.get('error_code')}: {payload.get('error_message', 'unknown error')}")
    return payload


def fetch_macro_series(api_key: str, session: requests.Session | None = None) -> list[FREDSeries]:
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("A FRED API key is required.")
    client = session or requests.Session()
    results: list[FREDSeries] = []
    retrieved_at = datetime.now(timezone.utc)

    for series_id, metadata in SERIES.items():
        common = {"api_key": api_key.strip(), "file_type": "json", "series_id": series_id}
        series_payload = _get_json(client, "series", common)
        definitions = series_payload.get("seriess")
        if not isinstance(definitions, list) or len(definitions) != 1:
            raise FREDDataError(f"FRED did not return metadata for {series_id}.")
        notes = str(definitions[0].get("notes") or "")
        if "copyright" in notes.lower():
            raise FREDDataError(
                f"{series_id} carries a third-party copyright note; it is excluded pending permission."
            )

        observations_payload = _get_json(
            client,
            "series/observations",
            {**common, "sort_order": "asc"},
        )
        observations = observations_payload.get("observations")
        if not isinstance(observations, list) or not observations:
            raise FREDDataError(f"FRED returned no observations for {series_id}.")

        rows = []
        for item in observations:
            raw = item.get("value")
            if raw in (None, "", "."):
                continue
            try:
                value = float(raw)
                observed_at = pd.to_datetime(item.get("date"), utc=True, errors="raise")
            except (TypeError, ValueError, OverflowError) as exc:
                raise FREDDataError(f"Malformed {series_id} observation.") from exc
            if not math.isfinite(value):
                raise FREDDataError(f"Non-finite numeric observation for {series_id} on {item.get('date')}.")
            rows.append({"date": observed_at, "value": value / metadata["scale"]})

        if not rows:
            raise FREDDataError(f"No numeric observations available for {series_id}.")
        frame = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
        if frame["date"].duplicated().any():
            duplicates = frame.loc[frame["date"].duplicated(keep=False), "date"].astype(str).tolist()
            raise FREDDataError(f"Duplicate observation dates for {series_id}: {duplicates[:5]}.")
        results.append(FREDSeries(
            series_id=series_id,
            label=metadata["label"],
            unit=metadata["unit"],
            display_unit=metadata["display_unit"],
            frequency=metadata["frequency"],
            description=metadata["description"],
            data=frame,
            retrieved_at=retrieved_at,
        ))
    return results
