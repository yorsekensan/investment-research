import unittest

import numpy as np
import pandas as pd

from analytics.portfolio_simulation import run_portfolio_simulation


def sample_history(count=900):
    time = pd.date_range("2018-01-01", periods=count, freq="D", tz="UTC")
    close = 5000 * np.exp(np.arange(count) * 0.0005 + 0.12 * np.sin(np.arange(count) / 35))
    action = np.array(["WAIT"] * count, dtype=object)
    action[250] = "BUY"
    action[520] = "REDUCE"
    action[650] = "BUY"
    return pd.DataFrame({
        "time": time, "close": close, "action": action,
        "ma_200": close * 0.98, "ema_13": close * 1.01,
        "ema_21": close * 0.99, "stoch_rsi_k": np.full(count, 50.0),
    })


class PortfolioSimulationTests(unittest.TestCase):
    def test_returns_three_benchmarks_and_costs(self):
        curve, summary, assumptions = run_portfolio_simulation(sample_history())
        self.assertEqual(set(summary["strategy"]), {"Buy & Hold", "Monthly DCA", "Signal Strategy"})
        self.assertEqual(len(curve), 900)
        self.assertTrue((summary["estimated_cost_usd"] >= 0).all())
        self.assertEqual(assumptions["execution"], "Next available daily close after signal close")

    def test_signal_executes_at_next_close_not_signal_close(self):
        history = pd.DataFrame({
            "time": pd.date_range("2026-01-01", periods=3, freq="D", tz="UTC"),
            "close": [100.0, 200.0, 300.0],
            "action": ["BUY", "WAIT", "WAIT"],
        })
        curve, summary, _ = run_portfolio_simulation(
            history, initial_capital=10000.0, monthly_contribution=0.0,
            fee_bps=0.0, slippage_bps=0.0,
        )
        # Day 0 signal is not executed at day 0 close; execution is at day 1 close.
        self.assertAlmostEqual(curve.loc[0, "Signal Strategy"], 10000.0)
        self.assertAlmostEqual(curve.loc[1, "Signal Strategy"], 10000.0)
        # Holding the BTC bought at 200 then marks the position to 300.
        self.assertAlmostEqual(curve.loc[2, "Signal Strategy"], 15000.0)
        signal = summary.loc[summary["strategy"] == "Signal Strategy"].iloc[0]
        self.assertEqual(signal["trade_count"], 1)

    def test_buy_hold_return_includes_entry_cost_against_deployed_capital(self):
        history = pd.DataFrame({
            "time": pd.date_range("2026-01-01", periods=3, freq="D", tz="UTC"),
            "close": [100.0, 100.0, 100.0],
            "action": ["WAIT", "WAIT", "WAIT"],
        })
        _, summary, _ = run_portfolio_simulation(
            history, initial_capital=10000.0, monthly_contribution=0.0,
            fee_bps=10.0, slippage_bps=10.0,
        )
        buy_hold = summary.loc[summary["strategy"] == "Buy & Hold"].iloc[0]
        self.assertAlmostEqual(buy_hold["ending_value_usd"], 9980.0)
        self.assertAlmostEqual(buy_hold["total_return_pct"], -0.2, places=8)

    def test_dca_uses_money_weighted_return_not_cagr(self):
        _, summary, _ = run_portfolio_simulation(sample_history())
        dca = summary.loc[summary["strategy"] == "Monthly DCA"].iloc[0]
        self.assertTrue(np.isnan(dca["cagr_pct"]))
        self.assertTrue(np.isfinite(dca["money_weighted_irr_pct"]))
        self.assertGreater(dca["total_contributed_usd"], 0)

    def test_rejects_large_data_gaps(self):
        data = sample_history()
        data.loc[500:, "time"] += pd.Timedelta(days=3)
        with self.assertRaises(ValueError):
            run_portfolio_simulation(data)

    def test_rejects_invalid_costs(self):
        with self.assertRaises(ValueError):
            run_portfolio_simulation(sample_history(), fee_bps=10000)

    def test_rejects_non_finite_assumptions(self):
        with self.assertRaises(ValueError):
            run_portfolio_simulation(sample_history(), fee_bps=float("nan"))

    def test_dca_risk_metrics_are_not_contaminated_by_contributions(self):
        _, summary, _ = run_portfolio_simulation(sample_history())
        dca = summary.loc[summary["strategy"] == "Monthly DCA"].iloc[0]
        self.assertTrue(np.isnan(dca["max_drawdown_pct"]))
        self.assertTrue(np.isnan(dca["annualized_volatility_pct"]))
        self.assertTrue(np.isnan(dca["sharpe_rf0"]))


if __name__ == "__main__":
    unittest.main()
