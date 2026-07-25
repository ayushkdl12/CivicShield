# Alert 360 — Backend

FastAPI modular monolith implementing the API contract shared with the Flutter app.

## Quick start

```bash
cp .env.example .env      # edit secrets
docker compose up --build
```

API docs (auto-generated, share this URL with your Flutter dev): `http://localhost:8000/docs`

## Structure

```
app/
  core/        # config, db session, redis, jwt/otp security
  models/      # SQLAlchemy ORM models
  schemas/     # Pydantic request/response schemas
  routers/     # HTTP endpoints, grouped by domain
  services/    # business logic: agency lookup, notifications, ws manager
alembic/       # DB migrations
```

## What's stubbed vs real

| Piece | Status |
|---|---|
| OTP + JWT auth | Functional |
| Incident CRUD | Functional |
| SOS trigger/cancel + WebSocket status stream | Functional |
| Media pre-signed S3 upload | Functional (needs real AWS/R2 credentials) |
| CCTV detection ingestion | Functional (confidence threshold + auto-incident creation) |
| SMS sending (OTP) | **Stubbed** — plug in Twilio or local NP SMS gateway in `routers/auth.py` |
| FCM/APNs push | **Stubbed** — needs device-token storage + real FCM call in `services/notification_service.py` |
| Agency nearest-match | **Naive** — in-memory Euclidean distance; swap for PostGIS `ST_Distance` once agency count grows |
| Dedup on CCTV detections | **Not implemented** — flagged with a TODO in `internal_cctv.py` |

## Next steps

1. `alembic revision --autogenerate -m "init"` then `alembic upgrade head` to create tables.
2. Seed a few `Agency` rows (with lat/lng and a `contact_endpoint`) so incident/SOS routing has something to match against.
3. Wire real SMS + FCM providers.
4. Give the AI/CCTV teammate the `/internal/cctv/detections` contract and the `X-Internal-Key` header value from `.env`.
5. Share `/docs` (OpenAPI/Swagger) with your Flutter dev — it's auto-generated from the schemas above and always in sync with the real endpoints.
