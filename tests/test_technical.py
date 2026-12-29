import unittest

import numpy as np
import pandas as pd

from analytics.technical import calculate_indicators


def make_candles(count=260, unfinished_last=False):
    close = 100.0 + np.arange(count, dtype=float) * 0.15 + 2.0 * np.sin(np.arange(count) / 2.0)
    opened = close - 0.2
    high = np.maximum(opened, close) + 0.5
    low = np.minimum(opened, close) - 0.5
    starts = pd.date_range("2020-01-01", periods=count, freq="D", tz="UTC")
    ends = starts + pd.Timedelta(days=1)
    closed = np.ones(count, dtype=bool)
    if unfinished_last:
        closed[-1] = False
    return pd.DataFrame({
        "open_time": starts,
        "close_time": ends,
        "open": opened,
        "high": high,
        "low": low,
        "close": close,
        "volume": np.full(count, 10.0),
        "is_closed": closed,
    })


class TechnicalIndicatorTests(unittest.TestCase):
    def test_only_completed_candles_are_used(self):
        result = calculate_indicators(make_candles(260, unfinished_last=True), "1D")
        self.assertEqual(len(result), 259)
        self.assertTrue(result["is_closed"].all())

    def test_ma_lookbacks_are_bar_based(self):
        result = calculate_indicators(make_candles(200), "1M")
        self.assertTrue(np.isnan(result.loc[198, "ma_200"]))
        self.assertAlmostEqual(result.loc[199, "ma_200"], result["close"].iloc[:200].mean())
        self.assertAlmostEqual(result.loc[49, "ma_50"], result["close"].iloc[:50].mean())

    def test_ema_seeded_from_initial_sma(self):
        result = calculate_indicators(make_candles(30), "1W")
        expected = result["close"].iloc[:13].mean()
        self.assertAlmostEqual(result.loc[12, "ema_13"], expected)
        self.assertTrue(np.isnan(result.loc[11, "ema_13"]))

    def test_stoch_rsi_is_bounded_when_defined(self):
        result = calculate_indicators(make_candles(100), "1D")
        valid = result["stoch_rsi_k"].dropna()
        self.assertGreater(len(valid), 0)
        self.assertTrue(((valid >= 0) & (valid <= 100)).all())
        valid_d = result["stoch_rsi_d"].dropna()
        self.assertTrue(((valid_d >= 0) & (valid_d <= 100)).all())

    def test_insufficient_history_remains_unavailable(self):
        result = calculate_indicators(make_candles(100), "1M")
        self.assertTrue(result["ma_200"].isna().all())
        self.assertTrue(result["ema_13"].notna().any())

    def test_stoch_rsi_warmup_requires_full_pipeline(self):
        result = calculate_indicators(make_candles(40), "1D")
        self.assertTrue(np.isnan(result.loc[12, "stoch_rsi_d"]))
        self.assertFalse(np.isnan(result.loc[13, "stoch_rsi_d"]))

    def test_flat_rsi_range_stays_undefined(self):
        data = make_candles(40)
        for column in ("open", "high", "low", "close"):
            data[column] = 100.0
        result = calculate_indicators(data, "1D")
        self.assertTrue(result["stoch_rsi_raw"].isna().all())
        self.assertTrue(result["stoch_rsi_k"].isna().all())
        self.assertTrue(result["stoch_rsi_d"].isna().all())

    def test_invalid_timeframe_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_indicators(make_candles(), "3D")

    def test_missing_closed_flag_is_rejected(self):
        data = make_candles().drop(columns=["is_closed"])
        with self.assertRaises(ValueError):
            calculate_indicators(data, "1D")

    def test_inconsistent_ohlc_is_rejected(self):
        data = make_candles()
        data.loc[0, "high"] = data.loc[0, "low"] - 1
        with self.assertRaises(ValueError):
            calculate_indicators(data, "1D")

    def test_duplicate_candle_close_time_is_rejected(self):
        data = make_candles()
        data.loc[1, "close_time"] = data.loc[2, "close_time"]
        with self.assertRaises(ValueError):
            calculate_indicators(data, "1D")


if __name__ == "__main__":
    unittest.main()
