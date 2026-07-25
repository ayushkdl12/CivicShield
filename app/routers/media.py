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
from app.services.cctv_model_service import cctv_model_service
from app.services.weapon_detection_service import weapon_detection_service
from fastapi import File, UploadFile, Form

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
    return {"message": "Upload confirmed", "media_id": media.id}


@router.post("/analyze")
async def analyze_media(
    lat: float = Form(0.0),
    lng: float = Form(0.0),
    file: UploadFile = File(...),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyzes an uploaded image for weapons/violence using ML models.
    If a hazard is detected, auto-creates an incident.
    """
    image_bytes = await file.read()
    
    # Run weapon detection first
    detected, confidence, weapon_type = weapon_detection_service.analyze_frame(image_bytes)
    hazard_name = f"weapon_detection_{weapon_type}" if weapon_type else "weapon"
    
    if not detected or confidence < 0.6:
        # Fallback to aggressive pose/violence detection
        detected, confidence = cctv_model_service.analyze_frame(image_bytes)
        hazard_name = "aggressive_pose"
        
    if not detected or confidence < 0.6:
        return {
            "message": "Media analyzed, no clear threats detected.",
            "detected": False
        }
        
    # Auto-create incident based on detection
    incident = Incident(
        reporter_id=user["user_id"],
        type="hazard",
        status="submitted",
        description=f"Auto-detected {hazard_name} (confidence {confidence:.2f}) from user upload.",
        lat=lat,
        lng=lng,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)
    
    return {
        "message": f"Threat detected ({hazard_name}). Incident auto-created.",
        "detected": True,
        "hazard_name": hazard_name,
        "confidence": confidence,
        "incident_id": incident.id
    }

