from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User, EmergencyContact
from app.schemas.schemas import UserOut, UserUpdate, EmergencyContactIn, EmergencyContactOut

router = APIRouter(tags=["profile"])


@router.get("/profile", response_model=UserOut)
async def get_profile(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user["user_id"]))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.put("/profile", response_model=UserOut)
async def update_profile(
    payload: UserUpdate, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.id == user["user_id"]))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if payload.name is not None:
        db_user.name = payload.name
    if payload.language_pref is not None:
        db_user.language_pref = payload.language_pref

    await db.commit()
    await db.refresh(db_user)
    return db_user


@router.get("/emergency-contacts", response_model=list[EmergencyContactOut])
async def list_contacts(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(EmergencyContact).where(EmergencyContact.user_id == user["user_id"])
    )
    return result.scalars().all()


@router.post("/emergency-contacts", response_model=EmergencyContactOut)
async def add_contact(
    payload: EmergencyContactIn, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    contact = EmergencyContact(user_id=user["user_id"], **payload.model_dump())
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    return contact


@router.delete("/emergency-contacts/{contact_id}")
async def delete_contact(
    contact_id: str, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(EmergencyContact).where(
            EmergencyContact.id == contact_id, EmergencyContact.user_id == user["user_id"]
        )
    )
    contact = result.scalar_one_or_none()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    await db.delete(contact)
    await db.commit()
    return {"message": "Deleted"}
