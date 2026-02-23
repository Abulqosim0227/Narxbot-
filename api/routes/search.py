from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import get_db
from api.schemas import ProductResponse, ProductSearchResponse
from api.services import SearchService

router = APIRouter()


@router.get("", response_model=ProductSearchResponse)
async def search_products(
    q: str = Query(..., min_length=1, max_length=200),
    category: Optional[str] = None,
    brand: Optional[str] = None,
    min_price: Optional[Decimal] = Query(None, ge=0),
    max_price: Optional[Decimal] = Query(None, ge=0),
    store_id: Optional[int] = None,
    in_stock: Optional[bool] = None,
    sort_by: str = Query("price_asc", pattern="^(price_asc|price_desc|rating|newest)$"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    products, total, cheapest = await service.search_products(
        query=q,
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        store_id=store_id,
        in_stock=in_stock,
        sort_by=sort_by,
        page=page,
        per_page=per_page,
    )

    return ProductSearchResponse(
        products=[ProductResponse.model_validate(p) for p in products],
        total=total,
        page=page,
        per_page=per_page,
        cheapest=ProductResponse.model_validate(cheapest) if cheapest else None,
    )


@router.get("/stores")
async def get_stores(
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    stores = await service.get_stores()

    return [
        {
            "id": s.id,
            "name": s.name,
            "slug": s.slug,
            "logo_url": s.logo_url,
        }
        for s in stores
    ]
