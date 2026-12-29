import unittest
from datetime import date, datetime, timezone
from io import BytesIO
import json
import tarfile
from unittest.mock import Mock

import pandas as pd
import requests

from data_providers.cryptoetf import CryptoETFFlowSnapshot
from data_providers.cryptoetf_archive import (
    CryptoETFArchiveError,
    fetch_private_cryptoetf_archive,
    merge_archive_with_live,
    parse_cryptoetf_archive,
)


def flow_record(day, total, retrieved, fund_flow=None):
    return {
        "source": "cryptoetf",
        "dataset": "btc_fund_flows",
        "record_date": day,
        "retrieved_at_utc": retrieved,
        "payload": {
            "total_usd_m": total,
            "provider_updated_at": "2026-12-29T09:00:00Z",
            "funds": [{"ticker": "IBIT", "issuer": "BlackRock", "net_flow_usd_m": fund_flow}],
        },
    }


def aum_record(day, total, retrieved):
    return {
        "source": "cryptoetf",
        "dataset": "btc_fund_aum",
        "record_date": day,
        "retrieved_at_utc": retrieved,
        "payload": {
            "total_net_assets_usd_m": total,
            "coins_held": 100.0,
            "supply_share_pct": 0.5,
            "provider_updated_at": "2026-12-29T09:00:00Z",
        },
    }


def make_tarball(records):
    payload = "".join(json.dumps(row) + "\n" for row in records).encode()
    output = BytesIO()
    with tarfile.open(fileobj=output, mode="w:gz") as bundle:
        info = tarfile.TarInfo("btc-intelligence-data-main/data/cryptoetf/btc_fund_flows/2026-12-28.jsonl")
        info.size = len(payload)
        bundle.addfile(info, BytesIO(payload))
    return output.getvalue()


class CryptoETFArchiveTests(unittest.TestCase):
    def test_parser_preserves_nulls_and_selects_latest_revision(self):
        records = [
            flow_record("2026-12-28", 10.0, "2026-12-29T09:00:00Z", None),
            flow_record("2026-12-28", 12.0, "2026-12-29T10:00:00Z", 12.0),
            flow_record("2026-12-29", 0.0, "2026-12-30T10:00:00Z", 0.0),
            aum_record("2026-12-28", 1000.0, "2026-12-29T10:00:00Z"),
        ]
        archive = parse_cryptoetf_archive(records)
        self.assertEqual(archive.flow_observation_count, 2)
        self.assertEqual(archive.flows.iloc[0]["total_net_flow_usd_m"], 12.0)
        self.assertEqual(archive.funds.iloc[0]["net_flow_usd_m"], 12.0)
        self.assertEqual(archive.aum_history.iloc[0]["total_net_assets_usd_m"], 1000.0)
        self.assertEqual(archive.first_flow_date, date(2026, 12, 28))
        self.assertEqual(archive.last_flow_date, date(2026, 12, 29))

    def test_parser_preserves_missing_as_missing(self):
        archive = parse_cryptoetf_archive([
            flow_record("2026-12-28", None, "2026-12-29T09:00:00Z", None)
        ])
        self.assertTrue(pd.isna(archive.flows.iloc[0]["total_net_flow_usd_m"]))
        self.assertTrue(pd.isna(archive.funds.iloc[0]["net_flow_usd_m"]))

    def test_fetch_uses_bearer_token_and_parses_tarball(self):
        response = Mock()
        response.content = make_tarball([
            flow_record("2026-12-28", 10.0, "2026-12-29T09:00:00Z", 10.0)
        ])
        response.raise_for_status.return_value = None
        session = Mock()
        session.get.return_value = response
        archive = fetch_private_cryptoetf_archive("read-only-token", session=session)
        self.assertEqual(archive.flow_observation_count, 1)
        kwargs = session.get.call_args.kwargs
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer read-only-token")

    def test_rejects_missing_token(self):
        with self.assertRaises(ValueError):
            fetch_private_cryptoetf_archive("")

    def test_rejects_failed_private_repository_access(self):
        session = Mock()
        session.get.side_effect = requests.HTTPError("forbidden")
        with self.assertRaises(CryptoETFArchiveError):
            fetch_private_cryptoetf_archive("bad-token", session=session)

    def test_live_rows_override_archive_for_matching_dates(self):
        archive = parse_cryptoetf_archive([
            flow_record("2026-12-28", 10.0, "2026-12-29T09:00:00Z", 10.0),
            flow_record("2026-12-27", -5.0, "2026-12-29T09:00:00Z", -5.0),
            aum_record("2026-12-29", 1000.0, "2026-12-29T09:00:00Z"),
        ])
        live = CryptoETFFlowSnapshot(
            flows=pd.DataFrame([
                {"date": date(2026, 12, 28), "total_net_flow_usd_m": 11.0},
                {"date": date(2026, 12, 29), "total_net_flow_usd_m": 2.0},
            ]),
            funds=pd.DataFrame([
                {"date": date(2026, 12, 28), "ticker": "IBIT", "issuer": "BlackRock", "net_flow_usd_m": 11.0}
            ]),
            fund_assets=pd.DataFrame(),
            total_net_assets_usd_m=1100.0,
            assets_as_of=date(2026, 12, 29),
            provider_updated_at=None,
            retrieved_at=datetime(2026, 12, 30, tzinfo=timezone.utc),
            history_window_days=30,
        )
        merged, aum = merge_archive_with_live(live, archive)
        self.assertEqual(len(merged.flows), 3)
        self.assertEqual(merged.flows.loc[merged.flows["date"] == date(2026, 12, 28), "total_net_flow_usd_m"].iloc[0], 11.0)
        self.assertEqual(len(aum), 1)
        self.assertEqual(aum.iloc[0]["total_net_assets_usd_m"], 1100.0)
        self.assertEqual(aum.iloc[0]["coins_held"], 100.0)
        self.assertEqual(aum.iloc[0]["supply_share_pct"], 0.5)


if __name__ == "__main__":
    unittest.main()
