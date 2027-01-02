import unittest

import numpy as np
import pandas as pd

from analytics.halving_backtest import build_signal_history, summarize_signals
from analytics.technical import calculate_indicators


def prices(count=1500):
    time = pd.date_range("2012-01-01", periods=count, freq="D", tz="UTC")
    close = 10 * np.exp(np.arange(count) * 0.001 + 0.08 * np.sin(np.arange(count) / 30))
    return pd.DataFrame({"time": time, "close": close})


class HalvingBacktestTests(unittest.TestCase):
    def test_cycle_assignment_uses_halving_boundaries(self):
        history = build_signal_history(prices(5000))
        pre_2012 = history.loc[history["time"] == pd.Timestamp("2012-11-27", tz="UTC")].iloc[0]
        at_2012 = history.loc[history["time"] == pd.Timestamp("2012-11-28", tz="UTC")].iloc[0]
        at_2016 = history.loc[history["time"] == pd.Timestamp("2016-07-09", tz="UTC")].iloc[0]
        self.assertEqual(pre_2012["halving_cycle"], "2012 pre-halving")
        self.assertEqual(pre_2012["cycle_day"], -1)
        self.assertEqual(at_2012["halving_cycle"], "2012 cycle")
        self.assertEqual(at_2016["halving_cycle"], "2016 cycle")
        self.assertEqual(at_2012["cycle_day"], 0)

    def test_future_returns_do_not_use_signal_close(self):
        history = build_signal_history(prices(500))
        index = 250
        expected = history.loc[index + 31, "close"] / history.loc[index + 1, "close"] - 1
        self.assertAlmostEqual(history.loc[index, "forward_return_30d"], expected)

    def test_last_horizon_is_unavailable_without_future_data(self):
        history = build_signal_history(prices(250))
        self.assertTrue(history.tail(181)["forward_return_180d"].isna().all())

    def test_summary_reports_sample_counts(self):
        history = build_signal_history(prices(1500))
        summary = summarize_signals(history)
        self.assertIn("observations", summary.columns)
        self.assertIn("buy_signals", summary.columns)
        self.assertIn("buy_n_30d", summary.columns)
        self.assertIn("bull_pct", summary.columns)

    def test_invalid_price_is_rejected(self):
        data = prices(300)
        data.loc[0, "close"] = 0
        with self.assertRaises(ValueError):
            build_signal_history(data)

    def test_missing_and_non_finite_prices_are_rejected(self):
        for invalid in (np.nan, np.inf):
            data = prices(300)
            data.loc[10, "close"] = invalid
            with self.assertRaises(ValueError):
                build_signal_history(data)

    def test_duplicate_timestamps_are_rejected(self):
        data = prices(300)
        data.loc[10, "time"] = data.loc[9, "time"]
        with self.assertRaises(ValueError):
            build_signal_history(data)

    def test_large_daily_gaps_are_rejected(self):
        data = prices(300)
        data.loc[150:, "time"] += pd.Timedelta(days=3)
        with self.assertRaises(ValueError):
            build_signal_history(data)

    def test_stoch_rsi_14_5_3_3_earliest_defined_value(self):
        # Use alternating gains/losses so the initial RSI lookback has a
        # non-zero range; monotonic prices can legitimately leave Stoch RSI
        # undefined beyond the minimum warm-up because its range is zero.
        time = pd.date_range("2012-01-01", periods=100, freq="D", tz="UTC")
        index = np.arange(100)
        close = 100 + 10 * np.sin(index * 0.8) + 0.03 * index
        history = build_signal_history(pd.DataFrame({"time": time, "close": close}))
        self.assertTrue(history["stoch_rsi_d"].iloc[:22].isna().all())
        self.assertFalse(np.isnan(history.loc[22, "stoch_rsi_d"]))

    def test_stoch_rsi_matches_technical_engine(self):
        source = prices(120)
        close = source["close"].to_numpy(dtype=float)
        candles = pd.DataFrame({
            "open_time": source["time"],
            "close_time": source["time"] + pd.Timedelta(days=1) - pd.Timedelta(milliseconds=1),
            "open": close,
            "high": close * 1.01,
            "low": close * 0.99,
            "close": close,
            "volume": np.full(len(close), 1.0),
            "is_closed": np.ones(len(close), dtype=bool),
        })
        technical = calculate_indicators(candles, "1D")
        backtest = build_signal_history(source)
        np.testing.assert_allclose(
            technical["stoch_rsi_k"].to_numpy(),
            backtest["stoch_rsi_k"].to_numpy(),
            rtol=0, atol=1e-12, equal_nan=True,
        )
        np.testing.assert_allclose(
            technical["stoch_rsi_d"].to_numpy(),
            backtest["stoch_rsi_d"].to_numpy(),
            rtol=0, atol=1e-12, equal_nan=True,
        )

    def test_ema_uses_same_sma_seed_as_technical_engine(self):
        history = build_signal_history(prices(300))
        close = history["close"].to_numpy(dtype=float)
        expected = close[0:13].mean()
        self.assertAlmostEqual(history.loc[12, "ema_13"], expected)
        alpha = 2.0 / 14.0
        expected_next = alpha * close[13] + (1.0 - alpha) * expected
        self.assertAlmostEqual(history.loc[13, "ema_13"], expected_next)


if __name__ == "__main__":
    unittest.main()
