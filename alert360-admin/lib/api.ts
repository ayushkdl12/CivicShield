const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface BackendMedia {
  id: string;
  type: string;
  storage_key: string;
  upload_status: string;
}

export interface BackendIncident {
  id: string;
  type: string;
  status: string;
  anonymous: boolean;
  description: string | null;
  lat: number | null;
  lng: number | null;
  agency_id: string | null;
  media?: BackendMedia[];
  created_at: string;
  updated_at: string;
}

export interface MediaDownloadUrlResponse {
  download_url: string;
}

export interface CCTVDetection {
  id: string;
  camera_id: string;
  zone_id: string;
  hazard_type: string;
  confidence: number;
  detected_at: string;
  clip_url: string | null;
}

export async function fetchIncidents(): Promise<BackendIncident[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/incidents/all/list`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch incidents');
    return await res.json();
  } catch (error) {
    console.error('Error fetching incidents from backend:', error);
    return [];
  }
}

export async function updateIncidentStatus(id: string, status: string): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE_URL}/incidents/${id}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    });
    return res.ok;
  } catch (error) {
    console.error('Error updating incident status:', error);
    return false;
  }
}

export async function transferIncidentToAgency(
  id: string,
  agencyName: string,
  transferNotes: string
): Promise<{ success: boolean; message: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}/incidents/${id}/transfer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        agency_name: agencyName,
        transfer_notes: transferNotes,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Transfer failed');
    return { success: true, message: data.message };
  } catch (error: any) {
    console.error('Error transferring incident:', error);
    return { success: false, message: error.message || 'Transfer failed' };
  }
}

export async function fetchMediaDownloadUrl(mediaId: string): Promise<string | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/media/${mediaId}/download-url`, { cache: 'no-store' });
    if (!res.ok) {
      return null;
    }
    const data = await res.json() as MediaDownloadUrlResponse;
    return data.download_url;
  } catch (error) {
    console.error('Error fetching media download URL:', error);
    return null;
  }
}

export async function fetchCCTVDetections(): Promise<CCTVDetection[]> {
  try {
    const res = await fetch(`${API_BASE_URL}/internal/cctv/events`, { cache: 'no-store' });
    if (!res.ok) throw new Error('Failed to fetch CCTV events');
    return await res.json();
  } catch (error) {
    console.error('Error fetching CCTV events:', error);
    return [];
  }
}
