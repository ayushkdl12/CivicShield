import os
import tempfile
import uuid
from datetime import datetime

import boto3
import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import CCTVDetectionEvent, Incident, Media
from app.schemas.schemas import MediaCompleteRequest, MediaUploadUrlOut, MediaUploadUrlRequest
from app.services.cctv_model_service import cctv_model_service
from app.services.weapon_detection_service import weapon_detection_service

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


def _generate_download_url(storage_key: str) -> str:
    return get_s3_client().generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.S3_BUCKET, "Key": storage_key},
        ExpiresIn=600,
    )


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


@router.get("/{media_id}/download-url")
async def get_media_download_url(media_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Media).where(Media.id == media_id))
    media = result.scalar_one_or_none()
    if not media or media.upload_status != "complete":
        raise HTTPException(status_code=404, detail="Media not found or not ready")

    try:
        download_url = _generate_download_url(media.storage_key)
        return {"download_url": download_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unable to generate download URL: {e}")


VIDEO_EXTENSIONS = (".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv", ".ts")


def _is_video_file(filename: str) -> bool:
    return any(filename.lower().endswith(ext) for ext in VIDEO_EXTENSIONS)


def _sample_video_frames(video_bytes: bytes, max_frames: int = 4) -> list[bytes]:
    tmp_path = None
    cap = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
            tmp.write(video_bytes)
            tmp_path = tmp.name

        cap = cv2.VideoCapture(tmp_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        step = max(1, total_frames // max_frames) if total_frames > 0 else 1

        sampled_frames: list[bytes] = []
        frame_index = 0

        while len(sampled_frames) < max_frames and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            if frame_index % step == 0:
                success, encoded = cv2.imencode('.jpg', frame)
                if success:
                    sampled_frames.append(encoded.tobytes())
            frame_index += 1

        return sampled_frames
    finally:
        if cap is not None:
            cap.release()
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def _detect_media_threat(file_bytes: bytes, filename: str) -> tuple[bool, float, str]:
    if _is_video_file(filename):
        frames = _sample_video_frames(file_bytes, max_frames=6)
        for frame_bytes in frames:
            detected, confidence, weapon_type = weapon_detection_service.analyze_frame(frame_bytes)
            if detected and confidence >= 0.6:
                return True, confidence, f"weapon_detection_{weapon_type}" if weapon_type else "weapon_detection"

            detected, confidence = cctv_model_service.analyze_frame(frame_bytes)
            if detected and confidence >= 0.6:
                return True, confidence, "aggressive_pose"

        return False, 0.0, ""

    detected, confidence, weapon_type = weapon_detection_service.analyze_frame(file_bytes)
    if detected and confidence >= 0.6:
        return True, confidence, f"weapon_detection_{weapon_type}" if weapon_type else "weapon_detection"

    detected, confidence = cctv_model_service.analyze_frame(file_bytes)
    if detected and confidence >= 0.6:
        return True, confidence, "aggressive_pose"

    return False, 0.0, ""


@router.post("/analyze")
async def analyze_media(
    lat: float = Form(0.0),
    lng: float = Form(0.0),
    file: UploadFile = File(...),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyzes an uploaded image or video for weapons/violence using ML models.
    If a hazard is detected, auto-creates a CCTV detection event and incident.
    """
    file_bytes = await file.read()

    detected, confidence, hazard_name = _detect_media_threat(file_bytes, file.filename or "upload")

    if not detected:
        return {
            "message": "Media analyzed, no clear threats detected.",
            "detected": False
        }

    event = CCTVDetectionEvent(
        camera_id="user_upload",
        zone_id=f"{lat:.6f},{lng:.6f}" if lat or lng else "user_upload",
        hazard_type=hazard_name,
        confidence=confidence,
        detected_at=datetime.utcnow(),
        clip_url=None,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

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

    media = Media(
        incident_id=incident.id,
        type="video" if _is_video_file(file.filename or "") else "image",
        storage_key=f"direct_analysis/{user['user_id']}/{uuid.uuid4()}_{file.filename}",
        upload_status="complete",
    )
    db.add(media)
    await db.commit()

    event.linked_incident_id = incident.id
    db.add(event)
    await db.commit()

    return {
        "message": f"Threat detected ({hazard_name}). Incident auto-created.",
        "detected": True,
        "hazard_name": hazard_name,
        "confidence": confidence,
        "incident_id": incident.id,
        "detection_id": event.id,
    }

