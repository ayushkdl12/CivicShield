from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.models import Incident, AuditLog
from app.schemas.schemas import IncidentCreate, IncidentOut, IncidentStatusUpdate, IncidentTransferRequest
from app.services.agency_service import find_nearest_agency
from app.services.notification_service import notify_agency_new_incident

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.post("", response_model=IncidentOut)
async def create_incident(
    payload: IncidentCreate, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    agency = await find_nearest_agency(db, payload.lat, payload.lng, incident_type=payload.type)

    incident = Incident(
        reporter_id=None if payload.anonymous else user["user_id"],
        type=payload.type,
        description=payload.description,
        lat=payload.lat,
        lng=payload.lng,
        anonymous=payload.anonymous,
        agency_id=agency.id if agency else None,
    )
    db.add(incident)
    await db.commit()
    await db.refresh(incident)

    db.add(AuditLog(actor_id=user["user_id"], action="incident_created",
                     target_type="incident", target_id=incident.id))
    await db.commit()

    if agency:
        await notify_agency_new_incident(agency, incident)

    return incident


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(
    incident_id: str, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # citizens can only view their own non-anonymous reports
    if user["role"] == "citizen" and incident.reporter_id != user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to view this incident")

    return incident


@router.get("", response_model=list[IncidentOut])
async def list_my_incidents(
    status: str | None = None,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Incident).where(Incident.reporter_id == user["user_id"])
    if status:
        query = query.where(Incident.status == status)
    query = query.order_by(Incident.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/{incident_id}/status", response_model=IncidentOut)
async def update_incident_status(
    incident_id: str,
    payload: IncidentStatusUpdate,
    user=Depends(require_role("agency_admin", "agency_dispatcher", "super_admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.status = payload.status
    await db.commit()
    await db.refresh(incident)

    db.add(AuditLog(actor_id=user["user_id"], action=f"incident_status_{payload.status}",
                     target_type="incident", target_id=incident.id))
    await db.commit()

    return incident


@router.get("/all/list", response_model=list[IncidentOut])
async def list_all_incidents(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Returns all incidents in the system for admin monitoring.
    """
    query = select(Incident).options(selectinload(Incident.media))
    if status:
        query = query.where(Incident.status == status)
    query = query.order_by(Incident.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/{incident_id}/transfer")
async def transfer_incident(
    incident_id: str,
    payload: IncidentTransferRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Transfers an incident and its associated evidence to a collaborating organization.
    """
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.status = "transferred"
    if payload.transfer_notes:
        incident.description = (incident.description or "") + f" [Transferred to {payload.agency_name}: {payload.transfer_notes}]"
    else:
        incident.description = (incident.description or "") + f" [Transferred to {payload.agency_name}]"
        
    db.add(AuditLog(
        actor_id="admin",
        action=f"transferred_to_{payload.agency_name.lower().replace(' ', '_')}",
        target_type="incident",
        target_id=incident.id
    ))
    await db.commit()
    await db.refresh(incident)

    return {
        "message": f"Incident {incident.id} successfully transferred to {payload.agency_name}",
        "incident": incident
    }

