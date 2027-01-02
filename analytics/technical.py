"""Deterministic higher-timeframe Bitcoin technical indicators.

Input candles must already be normalized to the selected timeframe and contain
an explicit is_closed flag. This module never treats a forming candle as final.
"""
from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd

Timeframe = Literal["1D", "1W", "1M"]
SUPPORTED_TIMEFRAMES = ("1D", "1W", "1M")
REQUIRED_COLUMNS = {
    "open_time", "close_time", "open", "high", "low", "close", "volume", "is_closed"
}


def _validate_candles(candles: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    if timeframe not in SUPPORTED_TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}. Use one of {SUPPORTED_TIMEFRAMES}.")
    if not isinstance(candles, pd.DataFrame):
        raise TypeError("candles must be a pandas DataFrame.")
    missing = REQUIRED_COLUMNS.difference(candles.columns)
    if missing:
        raise ValueError(f"Missing required candle columns: {sorted(missing)}")
    if candles.empty:
        return candles.copy()

    data = candles.copy()
    if not data["is_closed"].map(lambda value: isinstance(value, (bool, np.bool_))).all():
        raise ValueError("is_closed must contain explicit boolean values.")
    data = data.loc[data["is_closed"]].copy()
    if data.empty:
        return data

    for column in ("open_time", "close_time"):
        data[column] = pd.to_datetime(data[column], utc=True, errors="coerce")
        if data[column].isna().any():
            raise ValueError(f"{column} contains invalid timestamps.")

    numeric = ("open", "high", "low", "close", "volume")
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[list(numeric)].isna().any().any():
        raise ValueError("OHLCV values must be numeric and non-null.")
    if not np.isfinite(data[list(numeric)].to_numpy(dtype=float)).all():
        raise ValueError("OHLCV values must be finite.")
    if (data[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("OHLC prices must be greater than zero.")
    if (data["volume"] < 0).any():
        raise ValueError("Volume cannot be negative.")
    if (data["close_time"] <= data["open_time"]).any():
        raise ValueError("Each candle close_time must be after open_time.")
    if (data["high"] < data[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("Candle high is inconsistent with OHLC values.")
    if (data["low"] > data[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Candle low is inconsistent with OHLC values.")

    data = data.sort_values("close_time").reset_index(drop=True)
    if data["close_time"].duplicated().any():
        raise ValueError("Duplicate candle close_time values are not allowed.")
    if data["open_time"].duplicated().any():
        raise ValueError("Duplicate candle open_time values are not allowed.")

    # Indicator lookbacks are bar-based. A missing BTC candle must not silently
    # turn a 50-bar window into a longer calendar-time window.
    open_gaps = data["open_time"].diff().dropna()
    if timeframe == "1D" and (open_gaps != pd.Timedelta(days=1)).any():
        raise ValueError("Daily candles contain a missing or irregular UTC day.")
    if timeframe == "1W" and (open_gaps != pd.Timedelta(days=7)).any():
        raise ValueError("Weekly candles contain a missing or irregular UTC week.")
    if timeframe == "1M":
        month_number = data["open_time"].dt.year * 12 + data["open_time"].dt.month
        if (month_number.diff().dropna() != 1).any():
            raise ValueError("Monthly candles contain a missing or irregular UTC month.")
    return data


def _seeded_ema(values: pd.Series, period: int) -> pd.Series:
    """EMA seeded with the first period's SMA, then standard recursive EMA."""
    array = values.to_numpy(dtype=float)
    result = np.full(len(array), np.nan, dtype=float)
    if len(array) < period:
        return pd.Series(result, index=values.index)
    seed_index = period - 1
    result[seed_index] = float(np.mean(array[:period]))
    alpha = 2.0 / (period + 1.0)
    for index in range(period, len(array)):
        result[index] = alpha * array[index] + (1.0 - alpha) * result[index - 1]
    return pd.Series(result, index=values.index)


def _wilder_rsi(close: pd.Series, period: int) -> pd.Series:
    """Wilder RSI; first value is seeded from the first period price changes."""
    prices = close.to_numpy(dtype=float)
    result = np.full(len(prices), np.nan, dtype=float)
    if len(prices) <= period:
        return pd.Series(result, index=close.index)

    changes = np.diff(prices)
    gains = np.maximum(changes, 0.0)
    losses = np.maximum(-changes, 0.0)
    avg_gain = float(np.mean(gains[:period]))
    avg_loss = float(np.mean(losses[:period]))

    def to_rsi(gain: float, loss: float) -> float:
        if gain == 0.0 and loss == 0.0:
            return 50.0
        if loss == 0.0:
            return 100.0
        if gain == 0.0:
            return 0.0
        relative_strength = gain / loss
        return 100.0 - (100.0 / (1.0 + relative_strength))

    result[period] = to_rsi(avg_gain, avg_loss)
    for index in range(period + 1, len(prices)):
        change_index = index - 1
        avg_gain = ((period - 1) * avg_gain + gains[change_index]) / period
        avg_loss = ((period - 1) * avg_loss + losses[change_index]) / period
        result[index] = to_rsi(avg_gain, avg_loss)
    return pd.Series(result, index=close.index)


def calculate_indicators(candles: pd.DataFrame, timeframe: Timeframe) -> pd.DataFrame:
    """Return validated, completed candles plus MA/EMA/Stochastic RSI columns.

    Timeframe candles must already be aggregated upstream. Lookbacks are in bars.
    Insufficient history and mathematically undefined Stoch RSI are NaN.
    """
    data = _validate_candles(candles, timeframe)
    if data.empty:
        for column in ("ma_50", "ma_200", "ema_13", "ema_21", "rsi_14",
                       "stoch_rsi_raw", "stoch_rsi_k", "stoch_rsi_d"):
            data[column] = pd.Series(dtype="float64")
        return data

    close = data["close"].astype(float)
    data["ma_50"] = close.rolling(window=50, min_periods=50).mean()
    data["ma_200"] = close.rolling(window=200, min_periods=200).mean()
    data["ema_13"] = _seeded_ema(close, 13)
    data["ema_21"] = _seeded_ema(close, 21)

    rsi = _wilder_rsi(close, 14)
    data["rsi_14"] = rsi
    rsi_low = rsi.rolling(window=5, min_periods=5).min()
    rsi_high = rsi.rolling(window=5, min_periods=5).max()
    rsi_range = rsi_high - rsi_low
    raw = ((rsi - rsi_low) / rsi_range) * 100.0
    data["stoch_rsi_raw"] = raw.where(rsi_range > 0)
    data["stoch_rsi_k"] = data["stoch_rsi_raw"].rolling(window=3, min_periods=3).mean()
    data["stoch_rsi_d"] = data["stoch_rsi_k"].rolling(window=3, min_periods=3).mean()
    return data
