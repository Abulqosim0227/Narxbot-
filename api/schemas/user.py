from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    telegram_id: int
    username: Optional[str] = None
    first_name: str
    last_name: Optional[str] = None
    language_code: str
    is_premium: bool
    created_at: datetime


class AuthRequest(BaseModel):
    init_data: str = Field(..., min_length=10)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class FavoriteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    created_at: datetime


class AlertCreate(BaseModel):
    product_id: int
    target_price: Decimal = Field(..., gt=0)


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    target_price: Decimal
    is_triggered: bool
    is_active: bool
    created_at: datetime
    triggered_at: Optional[datetime] = None
