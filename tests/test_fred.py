import unittest

from data_providers.fred import FREDDataError, fetch_macro_series


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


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


class FREDAdapterTests(unittest.TestCase):
    def test_requires_api_key(self):
        with self.assertRaisesRegex(ValueError, "API key"):
            fetch_macro_series("")

    def test_excludes_series_with_copyright_note(self):
        with self.assertRaisesRegex(FREDDataError, "third-party copyright"):
            fetch_macro_series("test-key", session=FakeSession(copyrighted=True))

    def test_normalizes_and_skips_missing_observations(self):
        series = fetch_macro_series("test-key", session=FakeSession())
        self.assertEqual(len(series), 4)
        walcl = series[0]
        self.assertEqual(walcl.series_id, "WALCL")
        self.assertEqual(len(walcl.data), 2)
        self.assertAlmostEqual(walcl.data.iloc[-1]["value"], 101.0 / 1_000_000)


if __name__ == "__main__":
    unittest.main()
