import unittest
from unittest.mock import Mock

import pandas as pd

from data_providers.mempool_mining import (
    MempoolMiningError,
    fetch_mining_snapshot,
)


class MempoolMiningTests(unittest.TestCase):
    def session(self, payload):
        response = Mock()
        response.json.return_value = payload
        response.raise_for_status.return_value = None
        client = Mock()
        client.get.return_value = response
        return client

    def test_normalizes_hashrate_difficulty_and_current_values(self):
        client = self.session({
            "hashrates": [
                {"timestamp": 1767225600, "avgHashrate": 8.2e20},
                {"timestamp": 1767312000, "avgHashrate": 8.3e20},
            ],
            "difficulty": [
                {"time": 1767000000, "difficulty": 1.1e14, "height": 900000},
            ],
            "currentHashrate": 8.4e20,
            "currentDifficulty": 1.2e14,
        })
        snapshot = fetch_mining_snapshot("1y", session=client)
        self.assertEqual(len(snapshot.data), 2)
        self.assertEqual(snapshot.data.iloc[-1]["HashRate"], 8.3e20)
        self.assertEqual(len(snapshot.difficulty), 1)
        self.assertEqual(snapshot.current_hashrate_hs, 8.4e20)
        self.assertEqual(snapshot.current_difficulty, 1.2e14)
        self.assertEqual(snapshot.source, "mempool.space REST API")
        self.assertEqual(client.get.call_args.args[0], "https://mempool.space/api/v1/mining/hashrate/1y")

    def test_accepts_difficulty_time_field_from_mempool_api(self):
        client = self.session({
            "hashrates": [{"timestamp": 1767225600, "avgHashrate": 8.2e20}],
            "difficulty": [
                {"time": 1767000000, "difficulty": 1.1e14, "height": 900000, "adjustment": 0.98},
            ],
        })
        snapshot = fetch_mining_snapshot(session=client)
        self.assertEqual(len(snapshot.difficulty), 1)
        self.assertEqual(snapshot.difficulty.iloc[0]["difficulty"], 1.1e14)

    def test_accepts_timestamp_alias_for_difficulty(self):
        client = self.session({
            "hashrates": [{"timestamp": 1767225600, "avgHashrate": 8.2e20}],
            "difficulty": [{"timestamp": 1767000000, "difficulty": 1.1e14}],
        })
        snapshot = fetch_mining_snapshot(session=client)
        self.assertEqual(len(snapshot.difficulty), 1)

    def test_rejects_missing_hashrate_history(self):
        with self.assertRaises(MempoolMiningError):
            fetch_mining_snapshot(session=self.session({"hashrates": [], "difficulty": []}))

    def test_rejects_invalid_numeric_observations(self):
        with self.assertRaises(MempoolMiningError):
            fetch_mining_snapshot(session=self.session({
                "hashrates": [{"timestamp": 1767225600, "avgHashrate": "nan"}],
                "difficulty": [],
            }))

    def test_rejects_duplicate_timestamps(self):
        row = {"timestamp": 1767225600, "avgHashrate": 8.2e20}
        with self.assertRaises(MempoolMiningError):
            fetch_mining_snapshot(session=self.session({
                "hashrates": [row, row], "difficulty": [],
            }))

    def test_rejects_unknown_window(self):
        with self.assertRaises(ValueError):
            fetch_mining_snapshot("10y", session=Mock())


if __name__ == "__main__":
    unittest.main()
