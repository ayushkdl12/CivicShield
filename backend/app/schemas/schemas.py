from datetime import datetime
from pydantic import BaseModel, Field


# ---- Auth ----
class OTPRequest(BaseModel):
    phone: str


class OTPVerify(BaseModel):
    phone: str
    code: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


# ---- User / Profile ----
class UserOut(BaseModel):
    id: str
    phone: str
    name: str | None
    role: str
    language_pref: str

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    name: str | None = None
    language_pref: str | None = None


class EmergencyContactIn(BaseModel):
    name: str
    phone: str
    relation: str | None = None


class EmergencyContactOut(EmergencyContactIn):
    id: str

    class Config:
        from_attributes = True


# ---- Incidents ----
class IncidentCreate(BaseModel):
    type: str = Field(pattern="^(hazard|domestic_violence|child_abuse)$")
    description: str | None = None
    lat: float
    lng: float
    anonymous: bool = False


class MediaOut(BaseModel):
    id: str
    type: str
    storage_key: str
    upload_status: str

    class Config:
        from_attributes = True


class IncidentOut(BaseModel):
    id: str
    type: str
    status: str
    anonymous: bool
    description: str | None
    lat: float | None
    lng: float | None
    agency_id: str | None
    media: list[MediaOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class IncidentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(submitted|acknowledged|dispatched|resolved|transferred)$")


class IncidentTransferRequest(BaseModel):
    agency_id: str | None = None
    agency_name: str
    transfer_notes: str | None = None



# ---- SOS ----
class SOSTrigger(BaseModel):
    lat: float
    lng: float


class SOSOut(BaseModel):
    id: str
    status: str
    lat: float
    lng: float
    agency_id: str | None
    triggered_at: datetime
    resolved_at: datetime | None

    class Config:
        from_attributes = True


# ---- Media ----
class MediaUploadUrlRequest(BaseModel):
    incident_id: str | None = None
    type: str = Field(pattern="^(image|video)$")
    filename: str


class MediaUploadUrlOut(BaseModel):
    media_id: str
    upload_url: str
    storage_key: str


class MediaCompleteRequest(BaseModel):
    media_id: str
    incident_id: str | None = None


# ---- CCTV internal ingestion ----
class CCTVDetectionIn(BaseModel):
    camera_id: str
    zone_id: str
    hazard_type: str
    confidence: float
    detected_at: datetime
    clip_url: str | None = None


# ---- Alerts ----
class AlertOut(BaseModel):
    id: str
    type: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class FirebaseTokenRequest(BaseModel):
    id_token: str
