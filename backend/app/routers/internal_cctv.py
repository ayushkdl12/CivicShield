# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, Header, UploadFile, File, Form
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.core.database import get_db
from app.core.security import verify_internal_api_key
from app.models.models import CCTVDetectionEvent, Incident
from app.schemas.schemas import CCTVDetectionIn
from app.services.agency_service import find_nearest_agency
from app.services.notification_service import notify_agency_new_incident
from app.services.cctv_model_service import cctv_model_service
from app.services.weapon_detection_service import weapon_detection_service
from app.services.violence_detection_service import violence_detection_service
router = APIRouter(prefix="/internal/cctv", tags=["internal-cctv"])

# Only auto-create an incident if the model is reasonably confident —
# tune this threshold with the model-integration teammate.
CONFIDENCE_THRESHOLD = 0.75


@router.post("/detections")
async def ingest_detection(
    payload: CCTVDetectionIn,
    db: AsyncSession = Depends(get_db),
    x_internal_key: str = Header(...),
):
    """
    Called by the AI/CCTV model service (machine-to-machine, not user-authenticated).
    Auth via shared internal API key header — swap for mTLS in production.
    """
    verify_internal_api_key(x_internal_key)

    detection = CCTVDetectionEvent(
        camera_id=payload.camera_id,
        zone_id=payload.zone_id,
        hazard_type=payload.hazard_type,
        confidence=payload.confidence,
        detected_at=payload.detected_at,
        clip_url=payload.clip_url,
    )
    db.add(detection)
    await db.commit()
    await db.refresh(detection)

    if payload.confidence < CONFIDENCE_THRESHOLD:
        return {"message": "Detection logged, below auto-incident threshold", "detection_id": detection.id}

    # TODO: dedup — skip creating a new incident if an unresolved one already
    # exists for this zone_id + hazard_type within the last N minutes.

    incident = Incident(
        type="hazard",
        status="submitted",
        description=f"Auto-detected {payload.hazard_type} (confidence {payload.confidence:.2f})",
        zone_id=payload.zone_id,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    detection.linked_incident_id = incident.id
    await db.commit()

    agency = await find_nearest_agency(db, lat=0, lng=0, incident_type="hazard")
    # NOTE: replace lat/lng=0,0 with the zone's registered coordinates once
    # zones are modeled with geo data (see Agency.zone_id / a future Zone table).
    if agency:
        await notify_agency_new_incident(agency, incident)

    return {"message": "Incident auto-created", "detection_id": detection.id, "incident_id": incident.id}


@router.post("/analyze-frame")
async def analyze_frame(
    file: UploadFile = File(...),
    camera_id: str = Form(...),
    zone_id: str = Form(...),
    detected_at: datetime = Form(default_factory=datetime.utcnow),
    db: AsyncSession = Depends(get_db),
    x_internal_key: str = Header(...),
):
    """
    Called by an edge device or camera stream to upload an image frame directly.
    Runs the aggressive pose model on the frame, logs detection, and auto-routes incident.
    """
    verify_internal_api_key(x_internal_key)

    image_bytes = await file.read()
    detected, confidence = cctv_model_service.analyze_frame(image_bytes)

    detection = CCTVDetectionEvent(
        camera_id=camera_id,
        zone_id=zone_id,
        hazard_type="aggressive_pose",
        confidence=confidence,
        detected_at=detected_at,
        clip_url=None,
    )
    db.add(detection)
    await db.commit()
    await db.refresh(detection)

    if not detected or confidence < CONFIDENCE_THRESHOLD:
        return {
            "message": "Frame analyzed, no aggression detected or confidence below threshold",
            "detected": detected,
            "confidence": confidence,
            "detection_id": detection.id,
        }

    incident = Incident(
        type="hazard",
        status="submitted",
        description=f"Auto-detected aggressive_pose (confidence {confidence:.2f})",
        zone_id=zone_id,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    detection.linked_incident_id = incident.id
    await db.commit()

    agency = await find_nearest_agency(db, lat=0, lng=0, incident_type="hazard")
    if agency:
        await notify_agency_new_incident(agency, incident)

    return {
        "message": "Incident auto-created from aggressive pose detection",
        "detected": True,
        "confidence": confidence,
        "detection_id": detection.id,
        "incident_id": incident.id,
    }


@router.post("/analyze-frame-weapon")
async def analyze_frame_weapon(
    file: UploadFile = File(...),
    camera_id: str = Form(...),
    zone_id: str = Form(...),
    detected_at: datetime = Form(default_factory=datetime.utcnow),
    db: AsyncSession = Depends(get_db),
    x_internal_key: str = Header(...),
):
    """
    Called by an edge device or camera stream to upload an image frame directly.
    Runs the weapon detection model on the frame, logs detection, and auto-routes incident.
    """
    verify_internal_api_key(x_internal_key)

    image_bytes = await file.read()
    detected, confidence, weapon_type = weapon_detection_service.analyze_frame(image_bytes)

    if not weapon_type and detected:
        weapon_type = "weapon"

    hazard_name = f"weapon_detection_{weapon_type}" if weapon_type else "weapon_detection"

    detection = CCTVDetectionEvent(
        camera_id=camera_id,
        zone_id=zone_id,
        hazard_type=hazard_name,
        confidence=confidence,
        detected_at=detected_at,
        clip_url=None,
    )
    db.add(detection)
    await db.commit()
    await db.refresh(detection)

    if not detected or confidence < CONFIDENCE_THRESHOLD:
        return {
            "message": "Frame analyzed, no weapon detected or confidence below threshold",
            "detected": detected,
            "confidence": confidence,
            "weapon_type": weapon_type,
            "detection_id": detection.id,
        }

    incident = Incident(
        type="hazard",
        status="submitted",
        description=f"Auto-detected {hazard_name} (confidence {confidence:.2f})",
        zone_id=zone_id,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    detection.linked_incident_id = incident.id
    await db.commit()

    agency = await find_nearest_agency(db, lat=0, lng=0, incident_type="hazard")
    if agency:
        await notify_agency_new_incident(agency, incident)

    return {
        "message": "Incident auto-created from weapon detection",
        "detected": True,
        "confidence": confidence,
        "weapon_type": weapon_type,
        "detection_id": detection.id,
        "incident_id": incident.id,
    }


@router.post("/analyze-frame-violence")
async def analyze_frame_violence(
    file: UploadFile = File(...),
    camera_id: str = Form(...),
    zone_id: str = Form(...),
    detected_at: datetime = Form(default_factory=datetime.utcnow),
    db: AsyncSession = Depends(get_db),
    x_internal_key: str = Header(...),
):
    """
    Called by an edge device or camera stream to upload an image frame directly.
    Runs the violence detection model on the frame, logs detection, and auto-routes incident.
    """
    verify_internal_api_key(x_internal_key)

    image_bytes = await file.read()
    detected, confidence, detected_class = violence_detection_service.analyze_frame(image_bytes)

    hazard_name = f"violence_detection_{detected_class.lower()}" if detected_class else "violence_detection"

    detection = CCTVDetectionEvent(
        camera_id=camera_id,
        zone_id=zone_id,
        hazard_type=hazard_name,
        confidence=confidence,
        detected_at=detected_at,
        clip_url=None,
    )
    db.add(detection)
    await db.commit()
    await db.refresh(detection)

    if not detected or confidence < CONFIDENCE_THRESHOLD:
        return {
            "message": f"Frame analyzed, {detected_class} detected or confidence below threshold",
            "detected": detected,
            "confidence": confidence,
            "detected_class": detected_class,
            "detection_id": detection.id,
        }

    incident = Incident(
        type="hazard",
        status="submitted",
        description=f"Auto-detected {hazard_name} (confidence {confidence:.2f})",
        zone_id=zone_id,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    detection.linked_incident_id = incident.id
    await db.commit()

    agency = await find_nearest_agency(db, lat=0, lng=0, incident_type="hazard")
    if agency:
        await notify_agency_new_incident(agency, incident)

    return {
        "message": f"Incident auto-created from violence detection",
        "detected": True,
        "confidence": confidence,
        "detected_class": detected_class,
        "detection_id": detection.id,
        "incident_id": incident.id,
    }


@router.get("/events")
async def list_detection_events(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """
    Returns recent AI CCTV detection events for the Admin Portal live feed.
    """
    query = select(CCTVDetectionEvent).order_by(CCTVDetectionEvent.detected_at.desc()).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()
    return events


