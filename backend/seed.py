import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.models import Agency

async def seed_agencies():
    async with AsyncSessionLocal() as session:
        agencies = [
            Agency(
                name="Central Police Station",
                type="police",
                contact_endpoint="http://localhost:8000/internal/webhook/police",
                lat=27.7172,
                lng=85.3240,
                zone_id="zone-1"
            ),
            Agency(
                name="City Hospital",
                type="hospital",
                contact_endpoint="http://localhost:8000/internal/webhook/hospital",
                lat=27.7122,
                lng=85.3200,
                zone_id="zone-1"
            ),
            Agency(
                name="Neighborhood Security",
                type="security",
                contact_endpoint="http://localhost:8000/internal/webhook/security",
                lat=27.7200,
                lng=85.3300,
                zone_id="zone-2"
            )
        ]
        
        session.add_all(agencies)
        await session.commit()
        print(f"Seeded {len(agencies)} agencies successfully.")

if __name__ == "__main__":
    asyncio.run(seed_agencies())
