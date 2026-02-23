from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class StoreInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    logo_url: Optional[str] = None


class ProductBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: Optional[str] = None
    brand: Optional[str] = None
    image_url: Optional[str] = None
    product_url: str
    current_price: Decimal
    original_price: Optional[Decimal] = None
    currency: str = "UZS"
    rating: Optional[Decimal] = None
    review_count: int = 0
    in_stock: bool = True


class ProductResponse(ProductBase):
    store: StoreInfo
    created_at: datetime
    updated_at: datetime


class ProductSearchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    products: list[ProductResponse]
    total: int
    page: int
    per_page: int
    cheapest: Optional[ProductResponse] = None


class PriceHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    price: Decimal
    original_price: Optional[Decimal] = None
    recorded_at: datetime


class SearchQuery(BaseModel):
    q: str = Field(..., min_length=1, max_length=200)
    category: Optional[str] = None
    brand: Optional[str] = None
    min_price: Optional[Decimal] = Field(None, ge=0)
    max_price: Optional[Decimal] = Field(None, ge=0)
    store_id: Optional[int] = None
    in_stock: Optional[bool] = None
    sort_by: str = Field("price_asc", pattern="^(price_asc|price_desc|rating|newest)$")
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)
