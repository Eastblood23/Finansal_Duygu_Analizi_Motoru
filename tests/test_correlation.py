import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException

from app.api import correlation_routes


def history(*prices):
    day = 86400
    start = 1_767_225_600  # 2026-01-01 00:00 UTC
    return [{"timestamp": start + i * day, "price": p} for i, p in enumerate(prices)]


def market(symbol, prices):
    return {symbol: {"history": history(*prices)}}


class CorrelationRouteTests(unittest.IsolatedAsyncioTestCase):
    async def call(self, symbol, prices, sentiments):
        with patch.object(correlation_routes, "get_all_market_data", AsyncMock(return_value=market(symbol, prices))), \
             patch.object(correlation_routes, "daily_sentiments", AsyncMock(return_value=sentiments)) as daily:
            result = await correlation_routes.get_correlation_data(symbol, db=object())
        return result, daily

    async def test_unknown_symbol_is_rejected(self):
        with self.assertRaises(HTTPException) as caught:
            await correlation_routes.get_correlation_data("DOGE", db=object())
        self.assertEqual(caught.exception.status_code, 404)

    async def test_daily_change_news_counts_and_missing_days(self):
        sentiments = {"2026-01-02": {"score": 0.5, "count": 4, "positive": 3, "negative": 1, "neutral": 0}}
        result, _ = await self.call("BTC", [100.0, 110.0, 99.0], sentiments)
        self.assertEqual(result["sentiment_relevance"], "direct")
        first, second, third = result["data"]
        self.assertIsNone(first["change_pct"])
        self.assertEqual(second["change_pct"], 10.0)
        self.assertEqual(third["change_pct"], -10.0)
        self.assertEqual(second["sentiment_score"], 0.5)
        self.assertEqual((second["news_count"], second["positive"], second["negative"]), (4, 3, 1))
        # Haber olmayan gün nötr değil, bilinmiyor.
        self.assertIsNone(first["sentiment_score"])
        self.assertEqual(first["news_count"], 0)

    async def test_fx_has_no_sentiment_and_skips_the_news_query(self):
        for symbol in ("USD_TRY", "EUR_TRY"):
            result, daily = await self.call(symbol, [30.0, 31.0], {"2026-01-01": {"score": 1.0, "count": 9,
                                            "positive": 9, "negative": 0, "neutral": 0}})
            daily.assert_not_called()
            self.assertEqual(result["sentiment_relevance"], "none")
            for row in result["data"]:
                self.assertIsNone(row["sentiment_score"])
                self.assertIsNone(row["news_count"])
            self.assertTrue(result["sentiment_note"])

    async def test_indirect_assets_are_flagged(self):
        for symbol in ("GOLD", "BIST100"):
            result, daily = await self.call(symbol, [1.0, 2.0], {})
            daily.assert_awaited_once()
            self.assertEqual(result["sentiment_relevance"], "indirect")

    async def test_every_supported_symbol_has_coverage(self):
        from app.services.market_service import SYMBOLS
        self.assertEqual(set(SYMBOLS), set(correlation_routes.SENTIMENT_COVERAGE))
        self.assertEqual(set(SYMBOLS), set(correlation_routes.ASSET_TYPE_MAP))


if __name__ == "__main__":
    unittest.main()
