import unittest
import pandas as pd
from datetime import date, datetime, timezone
from unittest.mock import Mock

from data_providers.cryptoetf import CryptoETFDataError, fetch_btc_etf_flows


class CryptoETFAdapterTests(unittest.TestCase):
    def response(self, payload):
        response = Mock()
        response.json.return_value = payload
        response.raise_for_status.return_value = None
        return response

    def session(self, flow_payload=None, funds_payload=None):
        session = Mock()
        session.get.side_effect = [
            self.response(flow_payload or {
                "symbol": "BTC",
                "windowDays": 30,
                "updatedAt": "2026-12-29T04:47:15Z",
                "days": [
                    {"date": "2026-12-24", "totalUsdM": -10.5, "funds": [
                        {"ticker": "IBIT", "issuer": "BlackRock", "netFlowUsdM": -10.5},
                        {"ticker": "FBTC", "issuer": "Fidelity", "netFlowUsdM": None},
                    ]},
                    {"date": "2026-12-25", "totalUsdM": 0, "funds": [
                        {"ticker": "IBIT", "issuer": "BlackRock", "netFlowUsdM": 0}
                    ]},
                ],
            }),
            self.response(funds_payload or {
                "assets": [{"symbol": "BTC", "totalNetAssetsUsdM": 12345.6, "date": "2026-12-24"}],
                "funds": [
                    {"asset": "bitcoin", "ticker": "IBIT", "name": "iShares Bitcoin Trust ETF",
                     "issuer": "BlackRock", "netAssetsUsdM": 10000.0, "coinsHeld": 100.0,
                     "netAssetsDate": "2026-12-24"},
                ],
                "updatedAt": "2026-12-29T04:47:15Z",
            }),
        ]
        return session

    def test_normalizes_total_and_fund_flows_and_aum(self):
        session = self.session()
        snapshot = fetch_btc_etf_flows("test-key", session=session)
        self.assertEqual(snapshot.flows.iloc[0]["total_net_flow_usd_m"], -10.5)
        self.assertEqual(snapshot.flows.iloc[1]["total_net_flow_usd_m"], 0)
        fbtc_flow = snapshot.funds.loc[snapshot.funds["ticker"] == "FBTC", "net_flow_usd_m"].iloc[0]
        self.assertTrue(pd.isna(fbtc_flow))
        self.assertEqual(snapshot.total_net_assets_usd_m, 12345.6)
        self.assertEqual(snapshot.fund_assets.iloc[0]["ticker"], "IBIT")
        self.assertEqual(snapshot.fund_assets.iloc[0]["net_assets_usd_m"], 10000.0)
        self.assertEqual(snapshot.assets_as_of, date(2026, 12, 24))
        self.assertEqual(snapshot.history_window_days, 30)
        self.assertEqual(snapshot.provider_updated_at, datetime(2026, 12, 29, 4, 47, 15, tzinfo=timezone.utc))
        self.assertEqual(session.get.call_count, 2)
        self.assertIn("asset=btc", session.get.call_args_list[1].args[0])
        self.assertEqual(session.get.call_args_list[0].kwargs["headers"]["Authorization"], "Bearer test-key")

    def test_rejects_missing_key(self):
        with self.assertRaises(ValueError):
            fetch_btc_etf_flows("")

    def test_rejects_duplicate_dates(self):
        payload = {
            "windowDays": 30,
            "days": [
                {"date": "2026-12-24", "totalUsdM": 1, "funds": []},
                {"date": "2026-12-24", "totalUsdM": 2, "funds": []},
            ],
        }
        with self.assertRaises(CryptoETFDataError):
            fetch_btc_etf_flows("key", session=self.session(payload, {
                "assets": [], "funds": []
            }))

    def test_null_is_not_converted_to_zero(self):
        session = self.session({
            "windowDays": 30,
            "days": [{"date": "2026-12-24", "totalUsdM": None, "funds": [
                {"ticker": "IBIT", "issuer": "BlackRock", "netFlowUsdM": None}
            ]}],
        }, {"assets": [], "funds": []})
        snapshot = fetch_btc_etf_flows("key", session=session)
        self.assertTrue(pd.isna(snapshot.flows.iloc[0]["total_net_flow_usd_m"]))
        self.assertTrue(pd.isna(snapshot.funds.iloc[0]["net_flow_usd_m"]))

    def test_rejects_non_finite_values(self):
        session = self.session({
            "windowDays": 30,
            "days": [{"date": "2026-12-24", "totalUsdM": "nan", "funds": []}],
        }, {"assets": [], "funds": []})
        with self.assertRaises(CryptoETFDataError):
            fetch_btc_etf_flows("key", session=session)


if __name__ == "__main__":
    unittest.main()
