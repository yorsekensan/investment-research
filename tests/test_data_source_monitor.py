import json
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from monitor_data_sources import check_binance, check_coinmetrics, check_sosovalue_api, check_legal_documents, parse_utc, run_monitor

class DataSourceMonitorTests(unittest.TestCase):
    def test_sosovalue_missing_key_is_warning(self):
        self.assertEqual(check_sosovalue_api(Mock(), "")["status"], "warning")
    def test_sosovalue_valid_smoke_check(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None; r.json.return_value={"code":0,"data":[]}; session.get.return_value=r
        r.json.return_value={"code":0,"data":[{"date":"2026-12-28","total_net_inflow":1,"total_value_traded":2,"total_net_assets":3,"cum_net_inflow":4}]}
        result=check_sosovalue_api(session,"secret")
        self.assertEqual(result["status"],"healthy"); self.assertNotIn("secret",repr(result))
    def test_legal_document_change_requires_review(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None; r.content=b"changed terms"; r.status_code=200; r.headers={}; session.get.return_value=r
        results,changes=check_legal_documents(session,[{"id":"terms","url":"https://example.com/terms"}],{"terms":{"sha256":"old"}})
        self.assertEqual(results[0]["status"],"review_required"); self.assertEqual(len(changes),1)
    def test_legal_review_required_stays_latched_until_human_clearance(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None; r.content=b"same updated terms"; r.status_code=200; r.headers={}; session.get.return_value=r
        digest=__import__("hashlib").sha256(r.content).hexdigest()
        results,changes=check_legal_documents(session,[{"id":"terms","url":"https://example.com/terms"}],{"terms":{"sha256":digest,"status":"review_required"}})
        self.assertEqual(results[0]["status"],"review_required")
        self.assertEqual(changes,[])
    def test_legal_document_first_hash_is_baseline(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None; r.content=b"terms"; r.status_code=200; r.headers={}; session.get.return_value=r
        results,changes=check_legal_documents(session,[{"id":"terms","url":"https://example.com/terms"}],{})
        self.assertEqual(results[0]["status"],"healthy"); self.assertEqual(changes,[])
    def test_timestamp_requires_timezone(self):
        with self.assertRaises(ValueError): parse_utc("2026-12-29T00:00:00")
    def test_binance_valid_daily_kline(self):
        now=datetime(2026,12,29,12,tzinfo=timezone.utc); ms=int(now.timestamp()*1000); close=int(datetime(2026,12,29,0,tzinfo=timezone.utc).timestamp()*1000)
        session=Mock(); t=Mock(); t.json.return_value={"serverTime":ms}; t.raise_for_status.return_value=None
        k=Mock(); k.json.return_value=[[close-86400000,"87000","88000","86000","87500","10",close,"875000",100,"5","437500","0"]]; k.raise_for_status.return_value=None
        session.get.side_effect=[t,k]
        self.assertEqual(check_binance(session,now)["status"],"healthy")
    def test_binance_ignores_forming_candle(self):
        now=datetime(2026,12,29,12,tzinfo=timezone.utc); ms=int(now.timestamp()*1000)
        closed=int(datetime(2026,12,29,0,tzinfo=timezone.utc).timestamp()*1000)
        forming=int(datetime(2026,12,30,0,tzinfo=timezone.utc).timestamp()*1000)
        session=Mock(); t=Mock(); t.json.return_value={"serverTime":ms}; t.raise_for_status.return_value=None
        k=Mock(); k.json.return_value=[
            [closed-86400000,"87000","88000","86000","87500","10",closed,"875000",100,"5","437500","0"],
            [closed,"87500","89000","87000","88000","11",forming,"968000",110,"6","528000","0"]
        ]; k.raise_for_status.return_value=None; session.get.side_effect=[t,k]
        result=check_binance(session,now)
        self.assertEqual(result["latest_observation_at"],datetime.fromtimestamp(closed/1000,tz=timezone.utc).isoformat())

    def test_coinmetrics_null_latest_metric_is_not_healthy(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None
        r.json.return_value={"data":[{"asset":"btc","time":"2026-12-28T00:00:00Z","AdrActCnt":None,"HashRate":"8.2e20"}]}
        session.get.return_value=r
        with self.assertRaises(ValueError):
            check_coinmetrics(session,datetime(2026,12,29,12,tzinfo=timezone.utc))

    def test_coinmetrics_valid_observation(self):
        now=datetime(2026,12,29,12,tzinfo=timezone.utc); session=Mock(); r=Mock(); r.raise_for_status.return_value=None
        r.json.return_value={"data":[{"asset":"btc","time":"2026-12-28T00:00:00Z","AdrActCnt":"450000","HashRate":"8.2e20"}]}; session.get.return_value=r
        result=check_coinmetrics(session,now); self.assertEqual(result["status"],"healthy"); self.assertEqual(result["observation_age_hours"],36)
    def test_coinmetrics_missing_metric_rejected(self):
        session=Mock(); r=Mock(); r.raise_for_status.return_value=None; r.json.return_value={"data":[{"asset":"btc","time":"2026-12-28T00:00:00Z","AdrActCnt":"1"}]}; session.get.return_value=r
        with self.assertRaises(ValueError): check_coinmetrics(session,datetime(2026,12,29,12,tzinfo=timezone.utc))
    def test_monitor_persists_state_and_records_transition(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); registry=root/"registry.json"; state=root/"state.json"
            registry.write_text(json.dumps({"sources":[{"id":"binance_spot_btcusdt","provider":"Binance","operational_status":"active","rights_status":"review_required"}]}),encoding="utf-8")
            now=datetime(2026,12,29,12,tzinfo=timezone.utc); ms=int(now.timestamp()*1000); close=int(datetime(2026,12,29,0,tzinfo=timezone.utc).timestamp()*1000)
            session=Mock(); t=Mock(); t.json.return_value={"serverTime":ms}; t.raise_for_status.return_value=None
            k=Mock(); k.json.return_value=[[close-86400000,"87000","88000","86000","87500","10",close,"875000",100,"5","437500","0"]]; k.raise_for_status.return_value=None; session.get.side_effect=[t,k]
            result=run_monitor(session=session,now=now,registry_path=registry,state_path=state,env={})
            self.assertFalse(result["has_critical"]); self.assertTrue(state.exists()); self.assertEqual(result["reports"][0]["status"],"healthy")
            saved=json.loads(state.read_text(encoding="utf-8")); self.assertEqual(saved["sources"]["binance_spot_btcusdt"]["status"],"healthy")
            self.assertEqual(len(result["transitions"]),1); self.assertFalse(result["transitions"][0]["telegram_notified"])

if __name__=="__main__": unittest.main()
