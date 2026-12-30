from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.database import get_db
from app.services.market_service import get_all_market_data, SYMBOLS
from app.services.news_summary_service import daily_sentiments

router = APIRouter()

# Map ticker symbols to news asset_types
ASSET_TYPE_MAP = {
    "BTC": "CRYPTO",
    "GOLD": "GENERAL",
    "USD_TRY": "GENERAL",
    "EUR_TRY": "GENERAL",
    "BIST100": "GENERAL"
}

# Haber duygusunun varlıkla ilgisi: direct = varlığa özel haber akışı var,
# indirect = yalnızca genel piyasa haberleri var, none = anlamlı bir skor üretilemez.
SENTIMENT_COVERAGE = {
    "BTC": ("direct", "Kripto haber kaynaklarından hesaplanır."),
    "GOLD": ("indirect", "Altına özel bir haber akışı yok; genel piyasa haberlerinin duygusu gösterilir. "
                         "Dolaylı bir göstergedir."),
    "BIST100": ("indirect", "BIST'e özel bir haber akışı yok; haberler ağırlıklı olarak yurt dışı piyasalarından gelir. "
                            "Dolaylı bir göstergedir."),
    "USD_TRY": ("none", "Kur; faiz, enflasyon ve makro verilerle belirlenir. Mevcut haber akışı bu varlık için "
                        "anlamlı bir duygu skoru üretmediğinden yalnızca fiyat gösterilir."),
    "EUR_TRY": ("none", "Kur; faiz, enflasyon ve makro verilerle belirlenir. Mevcut haber akışı bu varlık için "
                        "anlamlı bir duygu skoru üretmediğinden yalnızca fiyat gösterilir."),
}

# Bir günün skorunun güvenilir sayılması için gereken en az haber sayısı.
MIN_RELIABLE_NEWS = 3


@router.get("/{symbol}")
async def get_correlation_data(symbol: str, db: AsyncSession = Depends(get_db)):
    if symbol not in SYMBOLS:
        raise HTTPException(status_code=404, detail="Symbol not supported")

    asset_type = ASSET_TYPE_MAP.get(symbol, "GENERAL")
    relevance, note = SENTIMENT_COVERAGE[symbol]
    market_data = (await get_all_market_data())[symbol]
    # Anlamsız olduğu varlıklarda sorguyu hiç çalıştırma; skor üretmiyoruz.
    sentiment_dict = {} if relevance == "none" else await daily_sentiments(db, asset_type)

    # market_data["history"] is [{"timestamp": ..., "price": ...}, ...]
    merged_data = []
    previous_price = None
    for item in market_data.get("history", []):
        dt = datetime.fromtimestamp(item["timestamp"], tz=timezone.utc)
        day_str = dt.strftime("%Y-%m-%d")
        price = item["price"]
        change_pct = round((price - previous_price) / previous_price * 100, 2) if previous_price else None
        previous_price = price

        day = sentiment_dict.get(day_str)
        row = {
            "date": day_str,
            "timestamp": item["timestamp"],
            "price": price,
            "change_pct": change_pct,
            # Haber yoksa duygu bilinmiyor (null); nötr sayılmaz.
            "sentiment_score": day["score"] if day else None,
        }
        if relevance == "none":
            row.update(news_count=None, positive=None, negative=None, neutral=None)
        else:
            row.update(
                news_count=day["count"] if day else 0,
                positive=day["positive"] if day else 0,
                negative=day["negative"] if day else 0,
                neutral=day["neutral"] if day else 0,
            )
        merged_data.append(row)

    return {
        "symbol": symbol,
        "asset_type": asset_type,
        "sentiment_relevance": relevance,
        "sentiment_note": note,
        "min_reliable_news": MIN_RELIABLE_NEWS,
        "data": merged_data
    }
