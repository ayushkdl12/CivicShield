# CivicShield

CivicShield is a public safety platform with three main parts in this repository:

- `backend/` — FastAPI backend for auth, incidents, SOS, and internal CCTV ingestion
- `alert360-client/` — Flutter mobile client
- `alert360-admin/` — Next.js admin dashboard

## Repository structure

```text
CivicShield/
├── backend/
├── alert360-client/
├── alert360-admin/
└── models/
```

## Quick start

### Backend (FastAPI)

```bash
cd backend
cp .env.example .env
docker compose up --build
```

API docs: `http://localhost:8000/docs`

### Admin dashboard (Next.js)

```bash
cd alert360-admin
npm install
npm run dev
```

### Mobile app (Flutter)

```bash
cd alert360-client
flutter pub get
flutter run
```

## Backend notes

Core backend modules live under `backend/app/`:

- `core/` config, database session, redis, auth/security setup
- `models/` SQLAlchemy ORM models
- `schemas/` Pydantic request/response schemas
- `routers/` domain-grouped HTTP endpoints
- `services/` business logic and integrations

Database migrations are in `backend/alembic/`.
