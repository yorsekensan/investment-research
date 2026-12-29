import unittest
from unittest.mock import Mock

from data_providers.binance_spot import (
    MarketDataError,
    TIMEFRAME_INTERVALS,
    fetch_btc_ohlcv,
)


def kline(open_ms, close_ms, close="50000"):
    return [
        open_ms, "49900", "50100", "49800", close, "12.5", close_ms,
        "625000", 1000, "6.2", "310000", "0",
    ]


class BinanceSpotAdapterTests(unittest.TestCase):
    def make_session(self, server_time, rows):
        session = Mock()
        time_response = Mock()
        time_response.status_code = 200
        time_response.headers = {}
        time_response.json.return_value = {"serverTime": server_time}
        time_response.raise_for_status.return_value = None
        kline_response = Mock()
        kline_response.status_code = 200
        kline_response.headers = {}
        kline_response.json.return_value = rows
        kline_response.raise_for_status.return_value = None
        session.get.side_effect = [time_response, kline_response]
        return session

    def test_supported_timeframes_map_to_provider_intervals(self):
        self.assertEqual(TIMEFRAME_INTERVALS, {"1D": "1d", "1W": "1w", "1M": "1M"})

    def test_normalizes_ohlcv_and_marks_forming_candle(self):
        day_ms = 86_400_000
        server_time = 1_700_000_000_000
        rows = [
            kline(server_time - 3 * day_ms, server_time - 2 * day_ms - 1),
            kline(server_time - 2 * day_ms, server_time - day_ms - 1),
            kline(server_time - day_ms, server_time + day_ms - 1),
        ]
        session = self.make_session(server_time, rows)
        snapshot = fetch_btc_ohlcv("1D", limit=3, session=session)

        self.assertEqual(snapshot.symbol, "BTCUSDT")
        self.assertEqual(snapshot.timeframe, "1D")
        self.assertEqual(snapshot.interval, "1d")
        self.assertEqual(len(snapshot.candles), 3)
        self.assertEqual(snapshot.candles["is_closed"].tolist(), [True, True, False])
        self.assertGreaterEqual(snapshot.candles.iloc[-1]["close_time"], snapshot.provider_server_time)
        self.assertTrue(snapshot.candles["open_time"].dt.tz is not None)
        self.assertEqual(
            list(snapshot.candles.columns),
            ["open_time", "close_time", "open", "high", "low", "close", "volume", "is_closed"],
        )
        self.assertEqual(session.get.call_count, 2)

    def test_requests_latest_candles_without_credentials(self):
        session = self.make_session(1_700_000_000_000, [kline(1_699_900_000_000, 1_699_999_999_999)])
        fetch_btc_ohlcv("1W", limit=50, session=session)
        call = session.get.call_args_list[1]
        self.assertEqual(call.args[0], "https://data-api.binance.vision/api/v3/klines")
        self.assertEqual(call.kwargs["params"]["symbol"], "BTCUSDT")
        self.assertEqual(call.kwargs["params"]["interval"], "1w")
        self.assertEqual(call.kwargs["params"]["limit"], 50)

    def test_invalid_timeframe_and_limit_are_rejected(self):
        with self.assertRaises(ValueError):
            fetch_btc_ohlcv("3D", session=Mock())
        with self.assertRaises(ValueError):
            fetch_btc_ohlcv("1D", limit=1001, session=Mock())

    def test_empty_provider_response_is_rejected(self):
        session = self.make_session(1_700_000_000_000, [])
        with self.assertRaises(MarketDataError):
            fetch_btc_ohlcv("1D", session=session)

    def test_malformed_provider_row_is_rejected(self):
        session = self.make_session(1_700_000_000_000, [["bad"]])
        with self.assertRaises(MarketDataError):
            fetch_btc_ohlcv("1D", session=session)


if __name__ == "__main__":
    unittest.main()
