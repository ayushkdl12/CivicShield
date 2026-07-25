from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, profile, incidents, sos, media, alerts, internal_cctv

from contextlib import asynccontextmanager

from app.core.database import engine, Base
import app.models.models  # noqa: F401 — register all ORM tables with Base

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-create tables for SQLite on startup
    if engine.url.drivername == "sqlite+aiosqlite":
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="Alert 360 API", version="0.1.0", lifespan=lifespan)

# Tighten allow_origins to your actual app domains before production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(incidents.router)
app.include_router(sos.router)
app.include_router(media.router)
app.include_router(alerts.router)
app.include_router(internal_cctv.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
