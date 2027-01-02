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

    def test_signal_executes_after_observation_not_same_close(self):
        curve, _, _ = run_portfolio_simulation(sample_history())
        self.assertAlmostEqual(curve.loc[250, "Signal Strategy"], 10000.0)
        self.assertNotAlmostEqual(curve.loc[251, "Signal Strategy"], 10000.0)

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
