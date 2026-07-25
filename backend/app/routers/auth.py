from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis_client import redis_client
from app.core.security import (
    generate_otp,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.config import settings
from app.models.models import User
from app.schemas.schemas import OTPRequest, OTPVerify, TokenPair, RefreshRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/otp/request")
async def request_otp(payload: OTPRequest):
    """
    Generates OTP, stores it in Redis with TTL, and sends via SMS provider.
    SMS sending is stubbed here — plug in Twilio/local NP SMS gateway in sms_service.
    """
    otp = generate_otp()
    await redis_client.set(f"otp:{payload.phone}", otp, ex=settings.OTP_TTL_SECONDS)

    # TODO: call actual SMS provider here
    # await sms_service.send_otp(payload.phone, otp)

    return {"message": "OTP sent", "ttl_seconds": settings.OTP_TTL_SECONDS}


@router.post("/otp/verify", response_model=TokenPair)
async def verify_otp(payload: OTPVerify, db: AsyncSession = Depends(get_db)):
    stored = await redis_client.get(f"otp:{payload.phone}")
    if stored is None or stored != payload.code:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    await redis_client.delete(f"otp:{payload.phone}")

    result = await db.execute(select(User).where(User.phone == payload.phone))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(phone=payload.phone, verified_at=datetime.now(timezone.utc))
        db.add(user)
        await db.commit()
        await db.refresh(user)
    elif user.verified_at is None:
        user.verified_at = datetime.now(timezone.utc)
        await db.commit()

    access = create_access_token(user.id, user.role)
    refresh = create_refresh_token(user.id, user.role)
    return TokenPair(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(payload: RefreshRequest):
    data = decode_token(payload.refresh_token)
    if data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Not a refresh token")

    access = create_access_token(data["sub"], data["role"])
    refresh = create_refresh_token(data["sub"], data["role"])
    return TokenPair(access_token=access, refresh_token=refresh)
