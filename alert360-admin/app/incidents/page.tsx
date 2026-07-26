'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { fetchIncidents, updateIncidentStatus, transferIncidentToAgency, fetchMediaDownloadUrl, BackendIncident } from '@/lib/api';

const collaboratingAgencies = [
  { id: 'agency-1', name: 'Central Police Department', type: 'Law Enforcement' },
  { id: 'agency-2', name: 'Metropolitan Fire & Rescue', type: 'Fire Services' },
  { id: 'agency-3', name: 'Emergency Medical Services (EMS)', type: 'Medical' },
  { id: 'agency-4', name: 'Regional Anti-Violence Taskforce', type: 'Specialized' },
  { id: 'agency-5', name: 'Child & Domestic Protection Bureau', type: 'Social Services' },
];

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<BackendIncident[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIncident, setSelectedIncident] = useState<BackendIncident | null>(null);
  const [transferAgency, setTransferAgency] = useState(collaboratingAgencies[0].name);
  const [transferNotes, setTransferNotes] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [actionMessage, setActionMessage] = useState('');
  const [mediaPreviewUrls, setMediaPreviewUrls] = useState<Record<string, string>>({});

  const loadData = async () => {
    setLoading(true);
    const data = await fetchIncidents();
    setIncidents(data);
    setLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    const loadMediaPreviews = async () => {
      const previews: Record<string, string> = {};
      await Promise.all(
        incidents.map(async (incident) => {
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

    if (incidents.length > 0) {
      loadMediaPreviews();
    }
  }, [incidents]);

  const summarizeEvidence = (media?: BackendIncident['media']) => {
    if (!media || media.length === 0) return 'No stored evidence';
    const counts = media.reduce((acc, item) => {
      acc[item.type] = (acc[item.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    return Object.entries(counts)
      .map(([type, count]) => `${count} ${type}${count > 1 ? 's' : ''}`)
      .join(', ');
  };

  const displayList = incidents;

  const handleApprove = async (id: string) => {
    const success = await updateIncidentStatus(id, 'acknowledged');
    if (success) {
      setActionMessage(`Incident #${id.slice(0, 8)} Approved & Acknowledged.`);
      loadData();
    } else {
      setActionMessage(`Failed to update status for #${id.slice(0, 8)}.`);
    }
  };

  const handleOpenTransfer = (incident: BackendIncident) => {
    setSelectedIncident(incident);
    setTransferNotes('');
    setModalOpen(true);
  };

  const handleConfirmTransfer = async () => {
    if (!selectedIncident) return;
    const res = await transferIncidentToAgency(selectedIncident.id, transferAgency, transferNotes);
    setModalOpen(false);
    setActionMessage(res.message);
    loadData();
  };

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Incidents" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 lg:p-margin-desktop">
            
            {/* Header */}
            <div className="flex justify-between items-center mb-6 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Incident Review & Transfer Center
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Inspect client reports, verify AI detections, approve, and dispatch to collaborating organizations
                </p>
              </div>
              <button onClick={loadData} className="px-4 py-2 bg-primary text-white font-label-md text-label-md uppercase rounded hover:bg-surface-container-highest hover:text-primary transition-all flex items-center gap-2">
                <span className="material-symbols-outlined text-sm">refresh</span>
                Refresh Backend Data
              </button>
            </div>

            {/* Notification Banner */}
            {actionMessage && (
              <div className="mb-6 p-4 bg-green-100 border border-green-300 text-green-800 rounded font-label-md flex justify-between items-center">
                <span>{actionMessage}</span>
                <button onClick={() => setActionMessage('')} className="text-green-800 font-bold">✕</button>
              </div>
            )}

            {/* Incident Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-md">
              {displayList.map((item) => (
                <div key={item.id} className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden flex flex-col justify-between shadow-sm">
                  <div className={`absolute top-0 left-0 w-1.5 h-full ${
                    item.status === 'transferred' ? 'bg-blue-600' :
                    item.status === 'acknowledged' ? 'bg-yellow-500' :
                    item.status === 'dispatched' ? 'bg-orange-500' : 'bg-secondary'
                  }`}></div>
                  
                  <div>
                    <div className="flex justify-between items-start mb-2 pl-2">
                      <div>
                        <span className="px-2 py-0.5 bg-surface-container-high border border-outline-variant font-mono text-xs rounded text-primary font-bold uppercase">
                          {item.type.replace(/_/g, ' ')}
                        </span>
                        <h3 className="font-headline-md text-headline-md text-primary font-bold mt-1">
                          ID: #{item.id.slice(0, 8)}
                        </h3>
                      </div>
                      <span className={`px-2.5 py-1 rounded text-xs font-bold uppercase ${
                        item.status === 'transferred' ? 'bg-blue-100 text-blue-800' :
                        item.status === 'acknowledged' ? 'bg-yellow-100 text-yellow-800' :
                        item.status === 'dispatched' ? 'bg-orange-100 text-orange-800' : 'bg-secondary text-white'
                      }`}>
                        {item.status}
                      </span>
                    </div>

                    <div className="pl-2 my-3 bg-surface-container-low p-3 rounded border border-outline-variant">
                      <p className="font-body-md text-body-md text-on-surface-variant text-sm font-medium">
                        {item.description || 'Client submitted situational alert.'}
                      </p>
                      <div className="mt-2 text-xs text-on-surface-variant/80 flex items-center gap-4">
                        <span>Reporter: {item.anonymous ? 'Anonymous Citizen' : 'Verified User'}</span>
                        <span>Location: Lat {item.lat || 0}, Lng {item.lng || 0}</span>
                      </div>
                    </div>

                    <div className="pl-2 mb-3 bg-surface-container-low p-3 rounded border border-outline-variant">
                      <h4 className="text-sm font-semibold text-primary mb-2">Stored Evidence</h4>
                      <p className="text-sm text-on-surface-variant">{summarizeEvidence(item.media)}</p>
                      {item.media && item.media.length > 0 && (
                        <div className="mt-3 flex flex-wrap gap-2">
                          {item.media.map((media) => (
                            <span key={media.id} className="px-2 py-1 rounded-full bg-surface-container-high border border-outline-variant text-xs font-medium text-on-surface-variant">
                              {media.type} · {media.id.slice(0, 8)}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>

                    {mediaPreviewUrls[item.id] && (
                      <div className="pl-2 mb-3">
                        <img
                          src={mediaPreviewUrls[item.id]}
                          alt="Evidence preview"
                          className="h-32 w-full object-cover rounded border border-outline-variant"
                        />
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="flex flex-wrap gap-2 pt-3 border-t border-surface-variant justify-end">
                    {item.status === 'submitted' && (
                      <button 
                        onClick={() => handleApprove(item.id)}
                        className="px-3 py-1.5 bg-green-700 text-white font-label-sm text-xs uppercase rounded hover:bg-green-800 transition-all flex items-center gap-1 font-bold"
                      >
                        <span className="material-symbols-outlined text-sm">check_circle</span>
                        Approve Report
                      </button>
                    )}

                    <button 
                      onClick={() => handleOpenTransfer(item)}
                      className="px-3 py-1.5 bg-primary text-white font-label-sm text-xs uppercase rounded hover:bg-surface-container-highest hover:text-primary transition-all flex items-center gap-1 font-bold"
                    >
                      <span className="material-symbols-outlined text-sm">share</span>
                      Transfer to Partner Org
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {/* Transfer Modal */}
            {modalOpen && selectedIncident && (
              <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
                <div className="bg-surface-container-lowest border-2 border-primary rounded-lg max-w-lg w-full p-6 shadow-2xl">
                  <div className="flex justify-between items-center border-b border-outline-variant pb-3 mb-4">
                    <h3 className="font-headline-md text-headline-md text-primary font-bold uppercase flex items-center gap-2">
                      <span className="material-symbols-outlined text-secondary">domain</span>
                      Transfer Incident #{selectedIncident.id.slice(0, 8)}
                    </h3>
                    <button onClick={() => setModalOpen(false)} className="text-on-surface-variant hover:text-primary">✕</button>
                  </div>

                  <p className="font-body-md text-body-md text-on-surface-variant text-sm mb-4">
                    Select a collaborating organization to transfer this incident and all associated evidence/AI detection metrics.
                  </p>

                  <div className="space-y-4">
                    <div>
                      <label className="block font-label-sm text-xs font-bold text-primary uppercase mb-1">
                        Collaborating Organization
                      </label>
                      <select 
                        value={transferAgency} 
                        onChange={(e) => setTransferAgency(e.target.value)}
                        className="w-full p-2.5 bg-surface border border-outline-variant rounded font-body-md text-primary font-medium"
                      >
                        {collaboratingAgencies.map((agency) => (
                          <option key={agency.id} value={agency.name}>
                            {agency.name} ({agency.type})
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block font-label-sm text-xs font-bold text-primary uppercase mb-1">
                        Transfer Notes & Instructions
                      </label>
                      <textarea
                        rows={3}
                        value={transferNotes}
                        onChange={(e) => setTransferNotes(e.target.value)}
                        placeholder="Add specific instructions, priority tags, or evidence notes for the receiving agency..."
                        className="w-full p-2.5 bg-surface border border-outline-variant rounded font-body-md text-primary text-sm"
                      />
                    </div>
                  </div>

                  <div className="mt-6 flex justify-end gap-3 pt-3 border-t border-outline-variant">
                    <button 
                      onClick={() => setModalOpen(false)}
                      className="px-4 py-2 bg-surface-container-high text-primary font-label-md text-xs uppercase rounded hover:bg-outline-variant font-bold"
                    >
                      Cancel
                    </button>
                    <button 
                      onClick={handleConfirmTransfer}
                      className="px-5 py-2 bg-secondary text-white font-label-md text-xs uppercase rounded hover:bg-red-700 transition-all font-bold flex items-center gap-1"
                    >
                      <span className="material-symbols-outlined text-sm">send</span>
                      Confirm Transfer
                    </button>
                  </div>
                </div>
              </div>
            )}

          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
