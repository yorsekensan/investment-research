from unittest.mock import Mock

import pytest

from data_providers.fred import FREDDataError, fetch_macro_series


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, copyrighted=False):
        self.copyrighted = copyrighted

    def get(self, url, params, timeout):
        if url.endswith("/series"):
            notes = "Copyright restrictions apply." if self.copyrighted else "Federal Reserve Board."
            return FakeResponse({"seriess": [{"id": params["series_id"], "notes": notes}]})
        return FakeResponse({
            "observations": [
                {"date": "2026-12-01", "value": "100.0"},
                {"date": "2026-12-02", "value": "."},
                {"date": "2026-12-03", "value": "101.0"},
            ]
        })


def test_fred_requires_api_key():
    with pytest.raises(ValueError, match="API key"):
        fetch_macro_series("")


def test_fred_excludes_series_with_copyright_note():
    with pytest.raises(FREDDataError, match="third-party copyright"):
        fetch_macro_series("test-key", session=FakeSession(copyrighted=True))


def test_fred_normalizes_and_skips_missing_observations():
    series = fetch_macro_series("test-key", session=FakeSession())
    assert len(series) == 4
    walcl = series[0]
    assert walcl.series_id == "WALCL"
    assert len(walcl.data) == 2
    assert walcl.data.iloc[-1]["value"] == pytest.approx(101.0 / 1_000_000)
