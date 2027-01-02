"""BTC close-based signal validation and halving-cycle analysis.

Signals are calculated at UTC daily close and evaluated from the following
observation onward. This is a research diagnostic, not a live trading system.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

HALVINGS = [
    ("2012 halving", "2012-11-28"),
    ("2016 halving", "2016-07-09"),
    ("2020 halving", "2020-05-11"),
    ("2024 halving", "2024-04-20"),
]


def _rsi_wilder(close: pd.Series, period: int = 14) -> pd.Series:
    """Wilder RSI seeded with the first period's simple average, matching Technical."""
    values = close.to_numpy(dtype=float)
    result = np.full(len(values), np.nan, dtype=float)
    if len(values) <= period:
        return pd.Series(result, index=close.index)
    changes = np.diff(values)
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
    for index in range(period + 1, len(values)):
        change_index = index - 1
        avg_gain = ((period - 1) * avg_gain + gains[change_index]) / period
        avg_loss = ((period - 1) * avg_loss + losses[change_index]) / period
        result[index] = to_rsi(avg_gain, avg_loss)
    return pd.Series(result, index=close.index)


def _seeded_ema(values: pd.Series, period: int) -> pd.Series:
    """Match the technical page: SMA seed, then recursive EMA."""
    array = values.to_numpy(dtype=float)
    result = np.full(len(array), np.nan, dtype=float)
    if len(array) < period:
        return pd.Series(result, index=values.index)
    result[period - 1] = float(np.mean(array[:period]))
    alpha = 2.0 / (period + 1.0)
    for index in range(period, len(array)):
        result[index] = alpha * array[index] + (1.0 - alpha) * result[index - 1]
    return pd.Series(result, index=values.index)


def build_signal_history(prices: pd.DataFrame) -> pd.DataFrame:
    """Build transparent Bull/Bear/Neutral and Buy/Wait/Reduce observations."""
    if not {"time", "close"}.issubset(prices.columns):
        raise ValueError("prices must contain time and close columns.")
    data = prices[["time", "close"]].copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    data["close"] = pd.to_numeric(data["close"], errors="coerce")
    if data[["time", "close"]].isna().any().any():
        raise ValueError("Historical prices contain missing or invalid timestamps/prices.")
    if not np.isfinite(data["close"].to_numpy(dtype=float)).all():
        raise ValueError("BTC close prices must be finite.")
    if (data["close"] <= 0).any():
        raise ValueError("BTC close prices must be positive.")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise ValueError("Historical prices contain duplicate timestamps.")
    if len(data) < 2:
        raise ValueError("At least two daily observations are required.")
    if (data["time"].diff().dropna() > pd.Timedelta(days=1, hours=12)).any():
        raise ValueError("Historical prices contain a gap larger than 36 hours.")
    close = data["close"]
    data["ma_50"] = close.rolling(50, min_periods=50).mean()
    data["ma_200"] = close.rolling(200, min_periods=200).mean()
    data["ema_13"] = _seeded_ema(close, 13)
    data["ema_21"] = _seeded_ema(close, 21)
    rsi = _rsi_wilder(close, 14)
    low = rsi.rolling(5, min_periods=5).min()
    high = rsi.rolling(5, min_periods=5).max()
    raw = ((rsi - low) / (high - low).replace(0, np.nan)) * 100
    data["stoch_rsi_k"] = raw.rolling(3, min_periods=3).mean()
    data["stoch_rsi_d"] = data["stoch_rsi_k"].rolling(3, min_periods=3).mean()

    bull = (close > data["ma_200"]) & (data["ma_50"] > data["ma_200"])
    bear = (close < data["ma_200"]) & (data["ma_50"] < data["ma_200"])
    data["regime"] = np.select([bull, bear], ["Bull", "Bear"], default="Neutral")
    k = data["stoch_rsi_k"]
    buy_cross = (k > 20) & (k.shift(1) <= 20)
    sell_cross = (k < 80) & (k.shift(1) >= 80)
    data["action"] = np.select(
        [bull & (data["ema_13"] > data["ema_21"]) & buy_cross,
         bear & (data["ema_13"] < data["ema_21"]) & sell_cross],
        ["BUY", "REDUCE"], default="WAIT"
    )
    # Evaluate from next daily observation, never the signal's own closing price.
    for horizon in (30, 90, 180):
        data[f"forward_return_{horizon}d"] = close.shift(-(horizon + 1)) / close.shift(-1) - 1
    data["halving_cycle"] = "Outside halving study"
    data["cycle_day"] = np.nan
    for index, (label, start) in enumerate(HALVINGS):
        start_ts = pd.Timestamp(start, tz="UTC")
        end_ts = pd.Timestamp(HALVINGS[index + 1][1], tz="UTC") if index + 1 < len(HALVINGS) else pd.Timestamp.max.tz_localize("UTC")
        cycle_name = label.replace(" halving", "")
        pre_mask = (data["time"] >= start_ts - pd.Timedelta(days=365)) & (data["time"] < start_ts)
        cycle_mask = (data["time"] >= start_ts) & (data["time"] < end_ts)
        data.loc[pre_mask, "halving_cycle"] = cycle_name + " pre-halving"
        data.loc[pre_mask, "cycle_day"] = (data.loc[pre_mask, "time"] - start_ts).dt.days
        data.loc[cycle_mask, "halving_cycle"] = cycle_name + " cycle"
        data.loc[cycle_mask, "cycle_day"] = (data.loc[cycle_mask, "time"] - start_ts).dt.days
    data["cycle_phase"] = "Outside halving study"
    day = data["cycle_day"]
    data.loc[day.between(-365, -1), "cycle_phase"] = "Pre-halving (-365 to -1d)"
    data.loc[day.between(0, 364), "cycle_phase"] = "Post-halving (0–364d)"
    data.loc[day.between(365, 899), "cycle_phase"] = "Expansion (365–899d)"
    data.loc[day >= 900, "cycle_phase"] = "Late cycle (900d+)"
    return data


def summarize_signals(history: pd.DataFrame, group_by: str = "halving_cycle") -> pd.DataFrame:
    """Summarize BUY/REDUCE signal outcomes by cycle; count and sample size included."""
    rows = []
    for label, group in history.groupby(group_by, sort=False):
        eligible = group[group["action"].isin(["BUY", "REDUCE"])]
        record = {group_by: label, "observations": len(group)}
        for regime in ("Bull", "Bear", "Neutral"):
            count = int((group["regime"] == regime).sum())
            record[f"{regime.lower()}_days"] = count
            record[f"{regime.lower()}_pct"] = float(count / len(group) * 100) if len(group) else np.nan
        for action in ("BUY", "REDUCE"):
            selected = eligible[eligible["action"] == action]
            record[f"{action.lower()}_signals"] = len(selected)
            for horizon in (30, 90, 180):
                outcomes = selected[f"forward_return_{horizon}d"].dropna()
                record[f"{action.lower()}_positive_{horizon}d_pct"] = (
                    float((outcomes > 0).mean() * 100) if len(outcomes) else np.nan
                )
                record[f"{action.lower()}_avg_return_{horizon}d_pct"] = (
                    float(outcomes.mean() * 100) if len(outcomes) else np.nan
                )
                record[f"{action.lower()}_n_{horizon}d"] = len(outcomes)
        rows.append(record)
    return pd.DataFrame(rows)
