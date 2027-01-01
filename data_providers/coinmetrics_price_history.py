"""Long-history BTC USD closing-price adapter using Coin Metrics Community API.

Coin Metrics PriceUSD is a daily reference closing price, not exchange OHLCV.
It is suitable for close-based historical indicator validation, not intraday
execution simulation. Attribution and coverage are surfaced by the UI.
"""
from __future__ import annotations

from datetime import datetime, timezone
import numpy as np
from urllib.parse import urlparse

import pandas as pd
import requests

BASE_URL = "https://community-api.coinmetrics.io/v4"
SOURCE = "Coin Metrics Community API"
START_DATE = "2010-07-18"


class HistoricalPriceError(RuntimeError):
    """Raised when historical BTC price data cannot be safely retrieved."""


def fetch_btc_price_history(
    start_time: str = START_DATE,
    end_time: str | None = None,
    session: requests.Session | None = None,
    timeout: float = 30.0,
) -> tuple[pd.DataFrame, datetime]:
    """Fetch all available daily BTC PriceUSD rows, following API pagination."""
    client = session or requests.Session()
    end = end_time or datetime.now(timezone.utc).date().isoformat()
    url = f"{BASE_URL}/timeseries/asset-metrics"
    params = {
        "assets": "btc",
        "metrics": "PriceUSD",
        "frequency": "1d",
        "start_time": start_time,
        "end_time": end,
        "page_size": 10000,
    }
    rows: list[dict] = []
    try:
        while url:
            response = client.get(url, params=params if "?" not in url else None, timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            batch = payload.get("data")
            if not isinstance(batch, list):
                raise HistoricalPriceError("Coin Metrics response is missing a data array.")
            rows.extend(batch)
            next_url = payload.get("next_page_url")
            if next_url:
                parsed = urlparse(next_url)
                if parsed.scheme != "https" or parsed.netloc != urlparse(BASE_URL).netloc:
                    raise HistoricalPriceError("Rejected pagination URL outside Coin Metrics Community API.")
            url = next_url
            params = None
            if len(rows) > 20000:
                raise HistoricalPriceError("Historical response exceeded the 20,000-row safety limit.")
    except (requests.RequestException, ValueError, TypeError) as exc:
        raise HistoricalPriceError(f"Coin Metrics historical price request failed: {exc}") from exc

    if not rows:
        raise HistoricalPriceError("Coin Metrics returned no BTC PriceUSD observations.")
    frame = pd.DataFrame(rows)
    if not {"time", "PriceUSD"}.issubset(frame.columns):
        raise HistoricalPriceError("Coin Metrics response does not contain time and PriceUSD.")
    frame["time"] = pd.to_datetime(frame["time"], utc=True, errors="coerce")
    frame["close"] = pd.to_numeric(frame["PriceUSD"], errors="coerce")
    if frame[["time", "close"]].isna().any().any():
        raise HistoricalPriceError("Coin Metrics returned invalid or missing timestamps/prices.")
    if not np.isfinite(frame["close"].to_numpy(dtype=float)).all() or (frame["close"] <= 0).any():
        raise HistoricalPriceError("Coin Metrics returned non-finite or non-positive BTC prices.")
    frame = frame[["time", "close"]].sort_values("time").reset_index(drop=True)
    if frame["time"].duplicated().any():
        raise HistoricalPriceError("Coin Metrics returned duplicate daily timestamps.")
    if frame.empty:
        raise HistoricalPriceError("No valid BTC prices remained after validation.")
    retrieved_at = datetime.now(timezone.utc)
    return frame, retrieved_at
