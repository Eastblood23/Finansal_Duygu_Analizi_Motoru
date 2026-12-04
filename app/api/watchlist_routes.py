from fastapi import APIRouter, Depends, HTTPException, Path, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel, field_validator

from app.database import get_db
from app.models import User, Watchlist
from app.auth import get_current_user
from app.limiter import limiter, authenticated_user_key
from app.services.market_service import SYMBOLS

# News categories plus ticker symbols: everything the frontend can add.
WATCHABLE_ASSETS = frozenset(SYMBOLS) | {"GENERAL", "CRYPTO"}

router = APIRouter()

class WatchlistCreate(BaseModel):
    asset_type: str

    @field_validator("asset_type")
    @classmethod
    def validate_asset_type(cls, value: str) -> str:
        if value not in WATCHABLE_ASSETS:
            raise ValueError("Desteklenmeyen varlık.")
        return value

class WatchlistResponse(BaseModel):
    id: int
    asset_type: str

@router.get("/", response_model=List[WatchlistResponse])
async def get_watchlist(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Watchlist).where(Watchlist.user_id == current_user.id))
    watchlists = result.scalars().all()
    return watchlists

@router.post("/", response_model=WatchlistResponse)
@limiter.limit("30/minute;300/hour", key_func=authenticated_user_key)
async def add_to_watchlist(request: Request, item: WatchlistCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Check if already exists
    result = await db.execute(
        select(Watchlist).where(Watchlist.user_id == current_user.id, Watchlist.asset_type == item.asset_type)
    )
    existing = result.scalars().first()  # Tolerate historical duplicates.
    if existing:
        raise HTTPException(status_code=400, detail="Bu varlık zaten takip listenizde.")
        
    new_item = Watchlist(user_id=current_user.id, asset_type=item.asset_type)
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    return new_item

@router.delete("/{item_id}")
@limiter.limit("30/minute;300/hour", key_func=authenticated_user_key)
async def remove_from_watchlist(request: Request, item_id: int = Path(ge=1, le=2147483647), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Watchlist).where(Watchlist.id == item_id, Watchlist.user_id == current_user.id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Öğe bulunamadı veya size ait değil.")
        
    await db.delete(item)
    await db.commit()
    return {"message": "Başarıyla silindi"}
