from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import get_db
from api.models import User
from api.schemas import AuthRequest, AuthResponse, UserResponse
from api.security import verify_telegram_webapp_data, create_access_token

router = APIRouter()


@router.post("/telegram", response_model=AuthResponse)
async def authenticate_telegram(
    request: AuthRequest,
    db: AsyncSession = Depends(get_db),
):
    telegram_user = verify_telegram_webapp_data(request.init_data)

    if not telegram_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Telegram authentication data",
        )

    query = select(User).where(User.telegram_id == telegram_user.id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            telegram_id=telegram_user.id,
            username=telegram_user.username,
            first_name=telegram_user.first_name,
            last_name=telegram_user.last_name,
            language_code=telegram_user.language_code or "uz",
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)
    else:
        user.username = telegram_user.username
        user.first_name = telegram_user.first_name
        user.last_name = telegram_user.last_name
        await db.flush()

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username}
    )

    return AuthResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )
