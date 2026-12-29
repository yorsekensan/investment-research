import unittest
from unittest.mock import Mock

import numpy as np

from data_providers.coinmetrics_community import (
    CoinMetricsDataError,
    SUPPORTED_BTC_METRICS,
    fetch_btc_network_metrics,
)


class CoinMetricsCommunityTests(unittest.TestCase):
    def make_session(self, payload):
        session = Mock()
        response = Mock()
        response.status_code = 200
        response.headers = {}
        response.json.return_value = payload
        response.raise_for_status.return_value = None
        session.get.return_value = response
        return session

    def test_normalizes_daily_btc_metrics_and_provenance(self):
        session = self.make_session({
            "data": [
                {"asset": "btc", "time": "2026-01-02T00:00:00.000000000Z",
                 "AdrActCnt": "450000", "HashRate": "8.2e20"},
                {"asset": "btc", "time": "2026-01-01T00:00:00Z",
                 "AdrActCnt": "440000", "HashRate": "8.1e20"},
            ]
        })
        snapshot = fetch_btc_network_metrics(limit=90, session=session)

        self.assertEqual(snapshot.asset, "btc")
        self.assertEqual(snapshot.frequency, "1d")
        self.assertEqual(snapshot.metrics, ("AdrActCnt", "HashRate"))
        self.assertEqual(len(snapshot.data), 2)
        self.assertEqual(snapshot.data.iloc[0]["AdrActCnt"], 440000)
        self.assertAlmostEqual(snapshot.data.iloc[1]["HashRate"], 8.2e20)
        self.assertTrue(snapshot.data["time"].dt.tz is not None)
        self.assertIsNotNone(snapshot.retrieved_at.tzinfo)
        self.assertEqual(snapshot.latest_observation_at.year, 2026)

        args = session.get.call_args
        self.assertEqual(args.args[0], "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics")
        self.assertEqual(args.kwargs["params"]["assets"], "btc")
        self.assertEqual(args.kwargs["params"]["frequency"], "1d")
        self.assertEqual(args.kwargs["params"]["limit_per_asset"], 90)

    def test_null_metric_values_remain_nan(self):
        session = self.make_session({
            "data": [{"asset": "btc", "time": "2026-01-01T00:00:00Z",
                      "AdrActCnt": None, "HashRate": "1.0"}]
        })
        snapshot = fetch_btc_network_metrics(session=session)
        self.assertTrue(np.isnan(snapshot.data.loc[0, "AdrActCnt"]))
        self.assertEqual(snapshot.data.loc[0, "HashRate"], 1.0)

    def test_rejects_unverified_or_paid_only_metrics(self):
        with self.assertRaises(ValueError):
            fetch_btc_network_metrics(metrics=("MVRV",), session=Mock())
        self.assertEqual(set(SUPPORTED_BTC_METRICS), {"AdrActCnt", "HashRate"})

    def test_rejects_invalid_limit_and_time_range(self):
        with self.assertRaises(ValueError):
            fetch_btc_network_metrics(limit=0, session=Mock())
        with self.assertRaises(ValueError):
            fetch_btc_network_metrics(
                start_time="2026-02-01", end_time="2026-01-01", session=Mock()
            )

    def test_rejects_empty_or_malformed_response(self):
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=self.make_session({"data": []}))
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=self.make_session({"data": ["bad-row"]}))

    def test_rejects_wrong_asset_and_duplicate_timestamps(self):
        wrong_asset = self.make_session({
            "data": [{"asset": "eth", "time": "2026-01-01T00:00:00Z",
                      "AdrActCnt": "1", "HashRate": "1"}]
        })
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=wrong_asset)

        duplicate = self.make_session({
            "data": [
                {"asset": "btc", "time": "2026-01-01T00:00:00Z",
                 "AdrActCnt": "1", "HashRate": "1"},
                {"asset": "btc", "time": "2026-01-01T00:00:00Z",
                 "AdrActCnt": "2", "HashRate": "2"},
            ]
        })
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=duplicate)

    def test_compares_mixed_timezone_inputs_as_utc(self):
        session = self.make_session({
            "data": [{"asset": "btc", "time": "2026-01-01T00:00:00Z",
                      "AdrActCnt": "1", "HashRate": "1"}]
        })
        snapshot = fetch_btc_network_metrics(
            start_time="2025-12-31T19:00:00-05:00",
            end_time="2026-01-02T00:00:00Z",
            session=session,
        )
        self.assertEqual(len(snapshot.data), 1)

    def test_rejects_provider_omitting_requested_metric(self):
        session = self.make_session({
            "data": [{"asset": "btc", "time": "2026-01-01T00:00:00Z",
                      "AdrActCnt": "1"}]
        })
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=session)

    def test_rejects_non_numeric_values(self):
        session = self.make_session({
            "data": [{"asset": "btc", "time": "2026-01-01T00:00:00Z",
                      "AdrActCnt": "unknown", "HashRate": "1"}]
        })
        with self.assertRaises(CoinMetricsDataError):
            fetch_btc_network_metrics(session=session)


if __name__ == "__main__":
    unittest.main()
