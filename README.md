# Alert360

This repository combines a FastAPI backend, a Next.js admin panel, and multiple AI detection runners for violence/weapon/ANPR detection.

## Overview

- `backend/` contains the FastAPI server, ORM models, API routers, and AI inference integration.
- `alert360-admin/` contains the React/Next.js admin dashboard client.
- `models/CrimeVisionAI/` contains the CrimeVision live detection scripts.
- `backend/numberplate/` contains the Nepali ANPR GUI scanner.

## Admin panel client

The admin panel provides the following functions:

- **Alerts**
  - Lists Firestore alerts plus backend auto-created incidents.
  - Displays alert ID, user, type, status, location, evidence summary, and description.
  - Shows image evidence preview thumbnails when backend incident media exists.
- **Incidents**
  - Loads backend incidents from `/incidents/all/list`.
  - Shows incident details, stored evidence counts, media item types, and history.
  - Approve incident reports and transfer incidents to partner agencies.
- **Analytics**
  - Visual summaries for alerts, incidents, and users.
- **Users**
  - Firestore user listing and search.
- **Live feed / dispatch / settings**
  - UI structure is present for monitoring, dispatch coordination, and configuration.

### How the admin panel connects to the backend

- The admin panel fetches backend incidents from `GET /incidents/all/list`.
- The backend returns `IncidentOut` objects with attached `media` evidence.
- Alerts shown in the UI are a combination of Firestore alerts and backend incident records.
- Media preview URLs are retrieved from `GET /media/{media_id}/download-url`.

## Backend API and AI integration

The backend exposes these key services:

- **FastAPI server** in `backend/app/main.py`
  - Includes routers for auth, profile, incidents, SOS, media, alerts, and internal CCTV.
  - Auto-creates SQLite tables for `sqlite+aiosqlite` on startup.
- **Incident management** in `backend/app/routers/incidents.py`
  - Creates and lists incidents.
  - Loads incident media via `selectinload(Incident.media)`.
- **Internal CCTV ingestion** in `backend/app/routers/internal_cctv.py`
  - `POST /internal/cctv/detections` for CrimeVision/AI model detections.
  - `POST /internal/cctv/analyze-frame*` for uploaded frame analysis.
  - Auto-creates `Incident` records when detection confidence passes the threshold.
- **Media evidence support**
  - `backend/app/routers/media.py` manages upload URLs, completion callbacks, and download URLs.
- **Notification flow**
  - When an incident is auto-created, the backend may notify the nearest agency.

## AI model runners

### 1. Live multi-model detection

File: `backend/inference/webcam.py`

What it does:
- Loads weapon, violence, and aggressive-pose (CCTV) YOLO models.
- Attempts to load Nepali ANPR detector.
- Runs webcam or video file feed.
- Draws bounding boxes and text overlays for detected threats.
- Periodically reads number plates and renders Devanagari script.

Run it with:

```powershell
Set-Location 'D:\CivicShield\backend'
py -3.13 inference\webcam.py
```

### 2. CrimeVision live CCTV detection

File: `models/CrimeVisionAI/live_webcam.py`

What it does:
- Runs the CrimeVision AI detection pipeline on the webcam feed.
- Detects violence/fight scenarios and saves alert images locally.
- Posts detections to the backend via `/internal/cctv/detections`.
- Uses `X-Internal-Key` and `CRIMEVISION_BACKEND_URL` environment variables.

Run it with:

```powershell
Set-Location 'D:\CivicShield\models\CrimeVisionAI'
py -3.13 live_webcam.py
```

### 3. Nepali ANPR plate scanner GUI

File: `backend/numberplate/platedetection.py`

What it does:
- Launches a Tkinter GUI for live camera or image/video input.
- Detects license plates using `backend/numberplate/anpr_detector.py`.
- Shows formatted English plate text, Nepali script conversion, and vehicle type.
- Keeps a history of unique plates.

Run it with:

```powershell
Set-Location 'D:\CivicShield\backend\numberplate'
py -3.13 platedetection.py
```

## Data flow and relationships

1. **AI model → backend**
   - CrimeVision script sends detections to `POST /internal/cctv/detections`.
   - Backend logs `CCTVDetectionEvent` entries.
   - If confidence is high, the backend auto-creates an `Incident` record.

2. **Backend → admin panel**
   - Admin panel loads incidents and evidence with `GET /incidents/all/list`.
   - UI displays evidence summaries and previews.

3. **Client uploads / media evidence**
   - The backend can also accept uploaded media and attach it to incidents.
   - `GET /media/{media_id}/download-url` returns a signed URL for preview.

## How to run everything

### Backend

```powershell
Set-Location 'D:\CivicShield\backend'
py -3.13 -m pip install -r requirements.txt
py -3.13 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Admin panel

```powershell
Set-Location 'D:\CivicShield\alert360-admin'
npm install
npm run dev
```

Then open:

- `http://localhost:3000` for the admin panel
- `http://localhost:8000/docs` for backend API docs

### CrimeVision AI detection

```powershell
Set-Location 'D:\CivicShield\models\CrimeVisionAI'
py -3.13 live_webcam.py
```

### Backend violence + ANPR live detection

```powershell
Set-Location 'D:\CivicShield\backend'
py -3.13 inference\webcam.py
```

### Dedicated ANPR plate scanner

```powershell
Set-Location 'D:\CivicShield\backend\numberplate'
py -3.13 platedetection.py
```

## Notes

- The admin panel can run in offline mode if Firebase env vars are missing, but full Firestore alert sync requires configured Firebase credentials.
- The backend uses SQLite automatically in development, and creates tables on startup for `sqlite+aiosqlite`.
- The internal CCTV ingestion route is the main contract for AI model alerts.
- The CrimeVision live model uses `X-Internal-Key` header and `CRIMEVISION_BACKEND_URL`; update these in your environment as needed.
