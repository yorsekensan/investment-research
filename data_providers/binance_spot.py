"""Public Binance Spot OHLCV adapter for BTC higher-timeframe research.

Uses the public market-data-only endpoint; no API key or account access is needed.
The adapter preserves exchange-specific BTCUSDT observations and marks the
currently forming candle as open using Binance server time.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import time
from typing import Any

import pandas as pd
import requests


BASE_URL = "https://data-api.binance.vision"
SOURCE_NAME = "Binance Spot"
SYMBOL = "BTCUSDT"
TIMEFRAME_INTERVALS = {"1D": "1d", "1W": "1w", "1M": "1M"}
KLINE_COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume",
    "close_time", "quote_asset_volume", "number_of_trades",
    "taker_buy_base_volume", "taker_buy_quote_volume", "ignore",
]


class MarketDataError(RuntimeError):
    """Raised when the provider response cannot be safely used."""


@dataclass(frozen=True)
class MarketDataSnapshot:
    candles: pd.DataFrame
    symbol: str
    timeframe: str
    interval: str
    source: str
    source_endpoint: str
    retrieved_at: datetime
    provider_server_time: datetime
    quote_currency: str = "USDT"
    volume_unit: str = "BTC"


def _get_json(
    session: requests.Session,
    endpoint: str,
    params: dict[str, Any] | None = None,
    timeout: float = 12.0,
) -> Any:
    url = f"{BASE_URL}{endpoint}"
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = session.get(url, params=params, timeout=timeout)
            if response.status_code == 429 or response.status_code >= 500:
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after and retry_after.isdigit() else (attempt + 1)
                if attempt < 2:
                    time.sleep(min(delay, 5.0))
                    continue
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise MarketDataError(f"Binance request failed for {endpoint}: {last_error}") from last_error


def fetch_btc_ohlcv(
    timeframe: str,
    limit: int = 1000,
    session: requests.Session | None = None,
) -> MarketDataSnapshot:
    """Fetch up to 1,000 latest BTCUSDT candles for 1D, 1W, or 1M.

    The provider returns candles chronologically. The forming latest candle is
    retained with is_closed=False so the analytics layer can exclude it.
    """
    if timeframe not in TIMEFRAME_INTERVALS:
        raise ValueError(f"Unsupported timeframe: {timeframe}. Use 1D, 1W, or 1M.")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise ValueError("limit must be an integer from 1 to 1000.")

    client = session or requests.Session()
    try:
        server_payload = _get_json(client, "/api/v3/time")
        server_time_ms = int(server_payload["serverTime"])
        server_time = datetime.fromtimestamp(server_time_ms / 1000, tz=timezone.utc)

        interval = TIMEFRAME_INTERVALS[timeframe]
        rows = _get_json(
            client,
            "/api/v3/klines",
            params={"symbol": SYMBOL, "interval": interval, "limit": limit, "timeZone": "0"},
        )
        if not isinstance(rows, list):
            raise MarketDataError("Binance kline response is not a list.")
        if not rows:
            raise MarketDataError("Binance returned no BTCUSDT candles.")

        normalized: list[list[Any]] = []
        for index, row in enumerate(rows):
            if not isinstance(row, list) or len(row) < 12:
                raise MarketDataError(f"Malformed kline row at index {index}.")
            try:
                normalized.append([
                    int(row[0]), float(row[1]), float(row[2]), float(row[3]),
                    float(row[4]), float(row[5]), int(row[6]), float(row[7]),
                    int(row[8]), float(row[9]), float(row[10]), str(row[11]),
                ])
            except (TypeError, ValueError, OverflowError) as exc:
                raise MarketDataError(f"Invalid numeric field in kline row {index}.") from exc

        data = pd.DataFrame(normalized, columns=KLINE_COLUMNS)
        data["open_time"] = pd.to_datetime(data["open_time"], unit="ms", utc=True)
        data["close_time"] = pd.to_datetime(data["close_time"], unit="ms", utc=True)
        data["is_closed"] = data["close_time"] < server_time
        data = data[[
            "open_time", "close_time", "open", "high", "low", "close", "volume", "is_closed"
        ]]
        data = data.sort_values("close_time").reset_index(drop=True)

        if data.empty:
            raise MarketDataError("No usable BTCUSDT candles after normalization.")
        return MarketDataSnapshot(
            candles=data,
            symbol=SYMBOL,
            timeframe=timeframe,
            interval=interval,
            source=SOURCE_NAME,
            source_endpoint=f"{BASE_URL}/api/v3/klines",
            retrieved_at=datetime.now(timezone.utc),
            provider_server_time=server_time,
        )
    except MarketDataError:
        raise
    except (KeyError, TypeError, ValueError, OverflowError, requests.RequestException) as exc:
        raise MarketDataError(f"Unable to normalize Binance BTCUSDT data: {exc}") from exc
