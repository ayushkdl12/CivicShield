'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { db } from '@/lib/firebase';
import { collection, onSnapshot, query, orderBy } from 'firebase/firestore';
import { fetchIncidents, fetchMediaDownloadUrl, BackendIncident, BackendMedia } from '@/lib/api';

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [backendAlerts, setBackendAlerts] = useState<BackendIncident[]>([]);
  const [mediaPreviewUrls, setMediaPreviewUrls] = useState<Record<string, string>>({});
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    try {
      if (!db) return;
      const q = query(collection(db, 'alerts'), orderBy('timestamp', 'desc'));
      const unsubscribe = onSnapshot(q, (snapshot) => {
        setAlerts(snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })));
      }, (err) => {
        console.error('Firestore snapshot error:', err);
      });
      return () => unsubscribe();
    } catch (e) {
      console.error('Firebase not configured:', e);
    }
  }, []);

  useEffect(() => {
    const loadBackendAlerts = async () => {
      const data = await fetchIncidents();
      setBackendAlerts(data);
    };

    loadBackendAlerts();
  }, []);

  useEffect(() => {
    const loadMediaPreviews = async () => {
      const previews: Record<string, string> = {};
      await Promise.all(
        backendAlerts.map(async (incident) => {
          const imageMedia = incident.media?.find((medium) => medium.type === 'image');
          if (imageMedia) {
            const url = await fetchMediaDownloadUrl(imageMedia.id);
            if (url) {
              previews[incident.id] = url;
            }
          }
        })
      );
      setMediaPreviewUrls(previews);
    };

    if (backendAlerts.length > 0) {
      loadMediaPreviews();
    }
  }, [backendAlerts]);

  const summarizeEvidence = (media?: BackendMedia[]) => {
    if (!media || media.length === 0) return 'None';
    const counts = media.reduce((acc, item) => {
      acc[item.type] = (acc[item.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    return Object.entries(counts)
      .map(([type, count]) => `${count} ${type}${count > 1 ? 's' : ''}`)
      .join(', ');
  };

  const combinedAlerts = [
    ...backendAlerts.map((incident) => ({
      id: incident.id,
      userName: incident.anonymous ? 'Anonymous' : 'Verified User',
      alertType: incident.type.replace(/_/g, ' '),
      status: incident.status || 'UNKNOWN',
      location:
        incident.lat != null && incident.lng != null
          ? `${incident.lat.toFixed(4)}, ${incident.lng.toFixed(4)}`
          : 'Unknown',
      description: incident.description || 'Auto-detected alert from backend',
      evidence: summarizeEvidence(incident.media),
      mediaPreviewUrl: mediaPreviewUrls[incident.id],
    })),
    ...alerts,
  ];

  const filteredAlerts = combinedAlerts.filter((alert) => {
    const search = searchTerm.toLowerCase();
    return (
      (alert.userName || '').toLowerCase().includes(search) ||
      (alert.id || '').toLowerCase().includes(search) ||
      (alert.location || '').toLowerCase().includes(search) ||
      (alert.alertType || '').toLowerCase().includes(search) ||
      (alert.description || '').toLowerCase().includes(search)
    );
  });

  const getStatusColor = (status: string) => {
    switch (status?.toUpperCase()) {
      case 'CRITICAL': return 'bg-red-100 text-red-800';
      case 'DISPATCHED': return 'bg-yellow-100 text-yellow-800';
      case 'RESOLVED': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Alerts" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6">
            <div className="flex justify-between items-center mb-8 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Alerts
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Monitor all active alerts
                </p>
              </div>
            </div>

            <div className="mb-6">
              <input
                type="text"
                placeholder="Search by user, ID, or location..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full px-4 py-2 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary outline-none"
              />
            </div>

            <div className="bg-surface-container-lowest border border-outline-variant rounded overflow-hidden">
              <table className="w-full">
                <thead className="bg-surface-container-high border-b border-outline-variant">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Alert ID</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">User</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Type</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Status</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Location</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Evidence</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-on-surface-variant uppercase">Description</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-outline-variant">
                  {filteredAlerts.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="px-6 py-12 text-center text-on-surface-variant">
                        No alerts found. Alerts will appear here when users trigger SOS signals.
                      </td>
                    </tr>
                  ) : (
                    filteredAlerts.map((alert) => (
                      <tr key={alert.id} className="hover:bg-surface-container-low transition-colors">
                        <td className="px-6 py-4 text-sm font-medium text-primary">#{alert.id.slice(0, 8)}</td>
                        <td className="px-6 py-4 text-sm text-on-surface-variant">{alert.userName || 'Anonymous'}</td>
                        <td className="px-6 py-4 text-sm text-on-surface-variant">{alert.alertType || 'SOS'}</td>
                        <td className="px-6 py-4 text-sm">
                          <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(alert.status)}`}>
                            {alert.status || 'UNKNOWN'}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-sm text-on-surface-variant">{alert.location || 'Pending'}</td>
                        <td className="px-6 py-4 text-sm text-on-surface-variant">
                          {alert.mediaPreviewUrl ? (
                            <div className="space-y-2">
                              <img
                                src={alert.mediaPreviewUrl}
                                alt="Evidence preview"
                                className="h-16 w-24 rounded object-cover border border-outline-variant"
                              />
                              <p className="text-xs text-on-surface-variant/80">{alert.evidence}</p>
                            </div>
                          ) : (
                            alert.evidence || 'None'
                          )}
                        </td>
                        <td className="px-6 py-4 text-sm text-on-surface-variant max-w-[24rem] truncate">{alert.description || 'No description'}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
