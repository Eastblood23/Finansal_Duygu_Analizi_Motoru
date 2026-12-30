import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import delete

from app.database import AsyncSessionLocal, engine, redis_client
from app.models import NewsItem
from app.services.news_summary_service import daily_sentiments


def noon(days_ago):
    base = datetime.now(timezone.utc).replace(hour=12, minute=0, second=0, microsecond=0)
    return base - timedelta(days=days_ago)


class DailySentimentsDbTests(unittest.IsolatedAsyncioTestCase):
    """Gerçek PostgreSQL ve Redis üzerinde; test verisi benzersiz bir asset_type ile ayrılır."""

    async def asyncSetUp(self):
        self.asset = "TEST-" + uuid4().hex[:12]
        async with engine.begin() as conn:
            await conn.run_sync(NewsItem.__table__.create, checkfirst=True)

    async def asyncTearDown(self):
        async with AsyncSessionLocal() as session:
            await session.execute(delete(NewsItem).where(NewsItem.asset_type == self.asset))
            await session.commit()
        keys = [key async for key in redis_client.scan_iter(match="*" + self.asset + "*")]
        if keys:
            await redis_client.delete(*keys)
        await redis_client.aclose()
        await engine.dispose()

    def item(self, label, score, published_at, other_asset=False):
        return NewsItem(
            source="TEST", asset_type="OTHER-" + self.asset if other_asset else self.asset,
            title="t", content="c", url="https://example.com/" + uuid4().hex,
            published_at=published_at, sentiment_label=label, sentiment_score=score)

    async def test_counts_scores_window_and_asset_isolation(self):
        async with AsyncSessionLocal() as session:
            session.add_all([
                self.item("positive", 0.9, noon(2)),
                self.item("negative", 0.8, noon(2)),
                self.item("neutral", 0.99, noon(2)),
                self.item("positive", 2, noon(2)),            # geçersiz güven: sayılmaz
                self.item("positive", 0.8, noon(3)),
                self.item("positive", 0.9, noon(40)),          # 30 günlük pencerenin dışında
                self.item("negative", 0.9, noon(2), other_asset=True),
            ])
            await session.commit()

        async with AsyncSessionLocal() as session:
            days = await daily_sentiments(session, self.asset)

        self.assertEqual(len(days), 2)
        busy = days[noon(2).strftime("%Y-%m-%d")]
        self.assertEqual((busy["count"], busy["positive"], busy["negative"], busy["neutral"]), (3, 1, 1, 1))
        self.assertAlmostEqual(busy["score"], (0.9 - 0.8 + 0.0) / 3, places=6)
        single = days[noon(3).strftime("%Y-%m-%d")]
        self.assertEqual((single["count"], single["positive"], single["negative"], single["neutral"]), (1, 1, 0, 0))
        self.assertAlmostEqual(single["score"], 0.8, places=6)
        # Haberi olmayan gün sözlükte hiç yer almaz (nötr sayılmaz).
        self.assertNotIn(noon(1).strftime("%Y-%m-%d"), days)

    async def test_asset_without_news_returns_empty(self):
        async with AsyncSessionLocal() as session:
            self.assertEqual(await daily_sentiments(session, self.asset), {})


if __name__ == "__main__":
    unittest.main()
