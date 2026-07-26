import httpx

from app.core.config import settings
from app.models.models import Agency, Incident, SOSEvent


async def push_to_user(user_id: str, notif_type: str, data: dict) -> None:
    """
    Sends a push notification via FCM (Android) / APNs (iOS).
    Look up the user's device token (store it on User or a separate DeviceToken table
    when the app registers for push) before calling this in production.
    """
    if not settings.FCM_SERVER_KEY:
        return  # no-op until FCM is configured

    # Example FCM HTTP v1 call — swap in the device token lookup + real payload shape.
    # async with httpx.AsyncClient() as client:
    #     await client.post(
    #         "https://fcm.googleapis.com/v1/projects/<project-id>/messages:send",
    #         headers={"Authorization": f"Bearer {settings.FCM_SERVER_KEY}"},
    #         json={"message": {"token": device_token, "data": data}},
    #     )
    return


async def notify_agency_new_incident(agency: Agency, incident: Incident) -> None:
    """
    Dispatches a new incident to an agency's webhook/integration endpoint.
    Falls back to a no-op if the agency has no contact_endpoint configured yet
    (useful for pilot agencies without a real integration — log/queue instead).
    """
    if not agency.contact_endpoint:
        return

    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            await client.post(
                agency.contact_endpoint,
                json={
                    "incident_id": incident.id,
                    "type": incident.type,
                    "lat": incident.lat,
                    "lng": incident.lng,
                    "anonymous": incident.anonymous,
                },
            )
        except httpx.HTTPError:
            # TODO: push to a retry queue instead of silently dropping
            pass


async def notify_agency_sos(agency: Agency, sos: SOSEvent) -> None:
    if not agency.contact_endpoint:
        return

    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            await client.post(
                agency.contact_endpoint,
                json={
                    "sos_id": sos.id,
                    "lat": sos.lat,
                    "lng": sos.lng,
                    "priority": "critical",
                },
            )
        except httpx.HTTPError:
            pass
