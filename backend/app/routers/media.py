import uuid

import boto3
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.models import Media, Incident
from app.schemas.schemas import MediaUploadUrlRequest, MediaUploadUrlOut, MediaCompleteRequest

router = APIRouter(prefix="/media", tags=["media"])

_s3_client = None

def get_s3_client():
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client(
            "s3",
            region_name=settings.S3_REGION,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            endpoint_url=settings.S3_ENDPOINT_URL or None,
        )
    return _s3_client



@router.post("/upload-url", response_model=MediaUploadUrlOut)
async def get_upload_url(
    payload: MediaUploadUrlRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """
    Returns a pre-signed S3 URL so the Flutter app uploads directly to object storage
    (do NOT proxy large video/image files through this API server).
    """
    storage_key = f"evidence/{user['user_id']}/{uuid.uuid4()}_{payload.filename}"

    media = Media(
        incident_id=payload.incident_id,
        type=payload.type,
        storage_key=storage_key,
        upload_status="pending",
    )
    db.add(media)
    await db.commit()
    await db.refresh(media)

    upload_url = get_s3_client().generate_presigned_url(
        "put_object",
        Params={"Bucket": settings.S3_BUCKET, "Key": storage_key},
        ExpiresIn=600,
    )

    return MediaUploadUrlOut(media_id=media.id, upload_url=upload_url, storage_key=storage_key)


@router.post("/complete")
async def complete_upload(
    payload: MediaCompleteRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Media).where(Media.id == payload.media_id))
    media = result.scalar_one_or_none()
    if not media:
        raise HTTPException(status_code=404, detail="Media record not found")

    media.upload_status = "complete"
    if payload.incident_id:
        media.incident_id = payload.incident_id
    await db.commit()

    return {"message": "Upload confirmed", "media_id": media.id}
