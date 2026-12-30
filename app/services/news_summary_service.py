from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func
from app.database import redis_client
from app.models import NewsItem
from app.services.cache_service import cached_json
from app.services.sentiment_service import signed_sentiment_expression


async def generation():
    return await redis_client.get("news:generation") or "0"


async def portfolio_sentiments(db):
    key = "news:summary:7d:v2:" + await generation()
    async def load():
        result = await db.execute(select(
            NewsItem.asset_type, func.avg(signed_sentiment_expression()).label("score"),
        ).where(NewsItem.published_at >= datetime.now(timezone.utc)-timedelta(days=7))
          .group_by(NewsItem.asset_type))
        return {row.asset_type: float(row.score) for row in result.all() if row.score is not None}
    return await cached_json(key, load, ttl=30)


async def daily_sentiments(db, asset_type):
    """Günlük ortalama duygu ve o güne ait haber sayıları (değer yoksa gün hiç yer almaz)."""
    key = "news:summary:30d:v3:" + asset_type + ":" + await generation()
    async def load():
        day = func.date_trunc("day", NewsItem.published_at)
        signed = signed_sentiment_expression()
        result = await db.execute(select(day.label("day"),
            func.avg(signed).label("score"),
            func.count(signed).label("total"),
            func.count(signed).filter(signed > 0).label("positive"),
            func.count(signed).filter(signed < 0).label("negative"))
            .where(NewsItem.asset_type == asset_type,
                   NewsItem.published_at >= datetime.now(timezone.utc)-timedelta(days=30))
            .group_by(day).order_by(day))
        days = {}
        for row in result.all():
            if row.score is None or not row.total:
                continue
            days[row.day.strftime("%Y-%m-%d")] = {
                "score": float(row.score),
                "count": int(row.total),
                "positive": int(row.positive),
                "negative": int(row.negative),
                "neutral": max(int(row.total) - int(row.positive) - int(row.negative), 0),
            }
        return days
    return await cached_json(key, load, ttl=30)
