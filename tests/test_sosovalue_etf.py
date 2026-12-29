import unittest
from unittest.mock import Mock
import numpy as np
from data_providers.sosovalue_etf import ETFDataError, fetch_us_btc_etf_flows

class SoSoValueETFTests(unittest.TestCase):
    def session(self, payload):
        s = Mock()
        r = Mock()
        r.status_code = 200
        r.headers = {}
        r.json.return_value = payload
        r.raise_for_status.return_value = None
        s.get.return_value = r
        return s

    def test_normalizes_rows_and_preserves_t_plus_one_nulls(self):
        s = self.session({"code": 0, "message": "success", "data": [
            {"date": "2026-12-28", "total_net_inflow": None, "total_value_traded": 1200, "total_net_assets": None, "cum_net_inflow": None},
            {"date": "2026-12-24", "total_net_inflow": -125, "total_value_traded": 3400, "total_net_assets": 110000, "cum_net_inflow": 56000},
        ]})
        snap = fetch_us_btc_etf_flows("test-secret", 30, s)
        self.assertEqual(snap.symbol, "BTC")
        self.assertEqual(snap.country_code, "US")
        self.assertEqual(snap.data.iloc[0]["total_net_inflow"], -125)
        self.assertTrue(np.isnan(snap.data.iloc[-1]["total_net_inflow"]))
        self.assertTrue(np.isnan(snap.data.iloc[-1]["total_net_assets"]))
        self.assertEqual(s.get.call_args.kwargs["headers"]["x-soso-api-key"], "test-secret")
        self.assertEqual(s.get.call_args.kwargs["params"], {"symbol": "BTC", "country_code": "US", "limit": 30})
        self.assertNotIn("test-secret", repr(snap))

    def test_rejects_missing_key_and_invalid_limit(self):
        with self.assertRaises(ValueError): fetch_us_btc_etf_flows("")
        with self.assertRaises(ValueError): fetch_us_btc_etf_flows("key", 0)
        with self.assertRaises(ValueError): fetch_us_btc_etf_flows("key", 301)

    def test_rejects_provider_error(self):
        with self.assertRaises(ETFDataError):
            fetch_us_btc_etf_flows("key", session=self.session({"code": 402901, "message": "quota exceeded", "data": None}))

    def test_rejects_empty_malformed_missing_or_non_numeric_data(self):
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": []}))
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": ["bad"]}))
        with self.assertRaises(ETFDataError):
            fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": [{"date": "2026-12-28", "total_net_inflow": 1}]}))
        row = {"date": "2026-12-28", "total_net_inflow": "bad", "total_value_traded": 1, "total_net_assets": 1, "cum_net_inflow": 1}
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": [row]}))

    def test_rejects_duplicate_dates_invalid_dates_and_negative_assets(self):
        row = {"date": "2026-12-28", "total_net_inflow": 1, "total_value_traded": 1, "total_net_assets": 1, "cum_net_inflow": 1}
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": [row, row]}))
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": [dict(row, date="bad")]}))
        with self.assertRaises(ETFDataError): fetch_us_btc_etf_flows("key", session=self.session({"code": 0, "data": [dict(row, total_net_assets=-1)]}))

if __name__ == "__main__":
    unittest.main()
