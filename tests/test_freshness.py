import unittest
from datetime import datetime, timedelta, timezone

from data_providers.freshness import format_observation_age


class ObservationFreshnessTests(unittest.TestCase):
    def test_missing_timestamp_is_not_supplied(self):
        self.assertEqual(format_observation_age(None), "Not supplied")

    def test_naive_timestamp_is_rejected_as_invalid(self):
        self.assertEqual(format_observation_age(datetime(2026, 1, 1)), "Invalid timezone")

    def test_age_is_reported_without_threshold_classification(self):
        now = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        observed = now - timedelta(hours=26)
        self.assertEqual(format_observation_age(observed, now=now), "26.0h ago")

    def test_small_future_clock_skew_is_clamped(self):
        now = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        observed = now + timedelta(minutes=2)
        self.assertEqual(format_observation_age(observed, now=now), "0.0h ago")

    def test_large_future_timestamp_is_flagged(self):
        now = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        observed = now + timedelta(minutes=10)
        self.assertEqual(format_observation_age(observed, now=now), "Future timestamp")


if __name__ == "__main__":
    unittest.main()
