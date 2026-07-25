from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import Agency

# Maps incident type -> agency type that should handle it.
INCIDENT_TO_AGENCY_TYPE = {
    "hazard": "security",
    "domestic_violence": "police",
    "child_abuse": "police",
    "sos": "police",
}


async def find_nearest_agency(
    db: AsyncSession, lat: float, lng: float, incident_type: str
) -> Agency | None:
    """
    MVP version: naive nearest-by-Euclidean-distance in Python.
    Replace with a PostGIS ST_Distance query (using geography columns + a spatial index)
    once agency count grows — this in-memory approach is fine for a small pilot dataset only.
    """
    agency_type = INCIDENT_TO_AGENCY_TYPE.get(incident_type, "police")

    result = await db.execute(select(Agency).where(Agency.type == agency_type))
    agencies = result.scalars().all()
    if not agencies:
        return None

    def dist(a: Agency) -> float:
        if a.lat is None or a.lng is None:
            return float("inf")
        return ((a.lat - lat) ** 2 + (a.lng - lng) ** 2) ** 0.5

    return min(agencies, key=dist)
