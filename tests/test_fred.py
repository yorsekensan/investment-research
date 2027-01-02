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
    def __init__(self, copyrighted=False, observations=None):
        self.copyrighted = copyrighted
        self.observations = observations or [
            {"date": "2026-12-01", "value": "100.0"},
            {"date": "2026-12-02", "value": "."},
            {"date": "2026-12-03", "value": "101.0"},
        ]

    def get(self, url, params, timeout):
        if url.endswith("/series"):
            notes = "Copyright restrictions apply." if self.copyrighted else "Federal Reserve Board."
            return FakeResponse({"seriess": [{"id": params["series_id"], "notes": notes}]})
        return FakeResponse({"observations": self.observations})


class FREDAdapterTests(unittest.TestCase):
    def test_requires_api_key(self):
        with self.assertRaisesRegex(ValueError, "API key"):
            fetch_macro_series("")

    def test_excludes_series_with_copyright_note(self):
        with self.assertRaisesRegex(FREDDataError, "third-party copyright"):
            fetch_macro_series("test-key", session=FakeSession(copyrighted=True))

    def test_normalizes_and_skips_provider_missing_observations(self):
        series = fetch_macro_series("test-key", session=FakeSession())
        self.assertEqual(len(series), 4)
        walcl = series[0]
        self.assertEqual(walcl.series_id, "WALCL")
        self.assertEqual(len(walcl.data), 2)
        self.assertAlmostEqual(walcl.data.iloc[-1]["value"], 101.0 / 1_000_000)

    def test_rejects_non_finite_observations(self):
        for bad_value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=bad_value):
                session = FakeSession(observations=[{"date": "2026-12-01", "value": bad_value}])
                with self.assertRaisesRegex(FREDDataError, "Non-finite"):
                    fetch_macro_series("test-key", session=session)

    def test_rejects_duplicate_observation_dates(self):
        session = FakeSession(observations=[
            {"date": "2026-12-01", "value": "100.0"},
            {"date": "2026-12-01", "value": "101.0"},
        ])
        with self.assertRaisesRegex(FREDDataError, "Duplicate observation dates"):
            fetch_macro_series("test-key", session=session)


if __name__ == "__main__":
    unittest.main()
