from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import get_db
from api.schemas import ProductResponse, PriceHistoryResponse
from api.services import SearchService, PriceService

router = APIRouter()


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    product = await service.get_product_by_id(product_id)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return ProductResponse.model_validate(product)


@router.get("/{product_id}/history", response_model=list[PriceHistoryResponse])
async def get_price_history(
    product_id: int,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    search_service = SearchService(db)
    product = await search_service.get_product_by_id(product_id)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    price_service = PriceService(db)
    history = await price_service.get_price_history(product_id, days)

    return [PriceHistoryResponse.model_validate(h) for h in history]


@router.get("/{product_id}/stats")
async def get_price_stats(
    product_id: int,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    search_service = SearchService(db)
    product = await search_service.get_product_by_id(product_id)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    price_service = PriceService(db)
    stats = await price_service.get_price_stats(product_id, days)
    lowest = await price_service.get_lowest_price(product_id)

    return {
        "product_id": product_id,
        "current_price": product.current_price,
        "lowest_ever": lowest,
        "stats": stats,
    }
