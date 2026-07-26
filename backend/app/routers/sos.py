import json

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, AsyncSessionLocal
from app.core.security import get_current_user, decode_token
from app.core.redis_client import redis_client
from app.models.models import SOSEvent, AuditLog
from app.schemas.schemas import SOSTrigger, SOSOut
from app.services.agency_service import find_nearest_agency
from app.services.notification_service import notify_agency_sos, push_to_user
from app.services.ws_manager import ws_manager

router = APIRouter(prefix="/sos", tags=["sos"])


@router.post("/trigger", response_model=SOSOut)
async def trigger_sos(
    payload: SOSTrigger, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    agency = await find_nearest_agency(db, payload.lat, payload.lng, incident_type="sos")

    sos = SOSEvent(
        user_id=user["user_id"],
        lat=payload.lat,
        lng=payload.lng,
        status="countdown",
        agency_id=agency.id if agency else None,
    )
    db.add(sos)
    await db.commit()
    await db.refresh(sos)

    db.add(AuditLog(actor_id=user["user_id"], action="sos_triggered",
                     target_type="sos_event", target_id=sos.id))
    await db.commit()

    # Publish to redis so websocket gateway + push notification job pick it up
    await redis_client.publish(f"sos:{sos.id}", json.dumps({"status": sos.status}))
    await push_to_user(user["user_id"], "sos_triggered", {"sos_id": sos.id})

    if agency:
        await notify_agency_sos(agency, sos)

    return sos


@router.post("/{sos_id}/cancel", response_model=SOSOut)
async def cancel_sos(
    sos_id: str, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(SOSEvent).where(SOSEvent.id == sos_id))
    sos = result.scalar_one_or_none()
    if not sos or sos.user_id != user["user_id"]:
        raise HTTPException(status_code=404, detail="SOS event not found")

    sos.status = "cancelled"
    await db.commit()
    await db.refresh(sos)

    await redis_client.publish(f"sos:{sos.id}", json.dumps({"status": sos.status}))
    return sos


@router.get("/{sos_id}/status", response_model=SOSOut)
async def get_sos_status(
    sos_id: str, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(SOSEvent).where(SOSEvent.id == sos_id))
    sos = result.scalar_one_or_none()
    if not sos:
        raise HTTPException(status_code=404, detail="SOS event not found")
    return sos


@router.websocket("/ws/{sos_id}")
async def sos_websocket(websocket: WebSocket, sos_id: str, token: str):
    """
    Client connects with: ws://host/sos/ws/{sos_id}?token=<access_token>
    Streams live status changes for a given SOS event via Redis pub/sub.
    """
    try:
        decode_token(token)
    except Exception:
        await websocket.close(code=4401)
        return

    await ws_manager.connect(sos_id, websocket)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(f"sos:{sos_id}")

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_text(message["data"])
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(f"sos:{sos_id}")
        ws_manager.disconnect(sos_id, websocket)
