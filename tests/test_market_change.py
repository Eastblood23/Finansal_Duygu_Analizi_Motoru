import json
import unittest
from unittest.mock import MagicMock, patch

from app.services.market_service import fetch_ticker_data


def yahoo_payload(closes, **meta):
    base = {"regularMarketPrice": closes[-1], "currency": "USD"}
    base.update(meta)
    return json.dumps({"chart": {"result": [{
        "meta": base,
        "timestamp": [1_767_225_600 + i * 86400 for i in range(len(closes))],
        "indicators": {"quote": [{"close": closes}]},
    }]}}).encode()


def fake_urlopen(payload):
    response = MagicMock()
    response.read.return_value = payload
    manager = MagicMock()
    manager.__enter__.return_value = response
    return manager


class DailyChangeTests(unittest.IsolatedAsyncioTestCase):
    async def fetch(self, payload, key="BTC", symbol="BTC-USD"):
        with patch("urllib.request.urlopen", return_value=fake_urlopen(payload)):
            return await fetch_ticker_data(key, symbol)

    async def test_previous_close_comes_from_history_when_yahoo_omits_it(self):
        # chartPreviousClose (30 gün önceki değer) yanlışlıkla kullanılmamalı.
        result = await self.fetch(yahoo_payload([50.0, 100.0, 110.0], chartPreviousClose=1.0))
        self.assertEqual(result["prev_close"], 100.0)
        self.assertAlmostEqual(result["change_pct"], 10.0)
        self.assertTrue(result["is_up"])

    async def test_negative_change_is_reported(self):
        result = await self.fetch(yahoo_payload([100.0, 90.0]))
        self.assertAlmostEqual(result["change_pct"], -10.0)
        self.assertFalse(result["is_up"])

    async def test_yahoo_previous_close_still_wins_when_present(self):
        result = await self.fetch(yahoo_payload([50.0, 100.0, 110.0], previousClose=105.0))
        self.assertEqual(result["prev_close"], 105.0)

    async def test_single_point_history_stays_unknown_not_zero(self):
        result = await self.fetch(yahoo_payload([100.0]))
        self.assertIsNone(result["prev_close"])
        self.assertIsNone(result["change_pct"])
        self.assertIsNone(result["is_up"])


if __name__ == "__main__":
    unittest.main()
