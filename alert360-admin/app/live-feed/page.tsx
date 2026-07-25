'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { fetchCCTVDetections, CCTVDetection } from '@/lib/api';

const baseCameras = [
  { id: 'cam-1', name: 'Zone 4 - Transit Hub', zone: 'Central Station' },
  { id: 'cam-2', name: 'Zone 1 - Central Park', zone: 'Park Avenue' },
  { id: 'cam-3', name: 'Zone 2 - Main Plaza', zone: 'Downtown' },
  { id: 'cam-4', name: 'Zone 3 - Highway Monitor', zone: 'I-95 Northbound' },
  { id: 'cam-5', name: 'Zone 5 - Residential', zone: 'Elm Street Block' },
  { id: 'cam-6', name: 'Zone 6 - Commercial', zone: '8th Street Corridor' },
];

export default function LiveFeedPage() {
  const [detections, setDetections] = useState<CCTVDetection[]>([]);

  useEffect(() => {
    const loadDetections = async () => {
      const data = await fetchCCTVDetections();
      setDetections(data);
    };

    loadDetections();
    const interval = setInterval(loadDetections, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Live Feed" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6">
            <div className="flex justify-between items-center mb-8 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Live CCTV AI Monitoring
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Real-time Computer Vision & Threat Detection Feed
                </p>
              </div>
              <div className="flex items-center gap-2 bg-secondary/10 px-4 py-2 rounded border border-secondary/20">
                <span className="w-2.5 h-2.5 rounded-full bg-secondary animate-ping"></span>
                <span className="font-label-sm text-label-sm text-secondary font-bold uppercase">
                  AI Inference Engine Active
                </span>
              </div>
            </div>

            {/* AI Detections Banner if any active */}
            {detections.length > 0 && (
              <div className="mb-8 bg-surface-container-lowest border-2 border-secondary rounded p-4">
                <h3 className="font-label-md text-label-md text-secondary font-bold uppercase mb-3 flex items-center gap-2">
                  <span className="material-symbols-outlined text-sm">warning</span>
                  Recent AI Model Detection Alerts ({detections.length})
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                  {detections.slice(0, 6).map((det) => (
                    <div key={det.id} className="bg-surface-container-high p-3 rounded border border-outline-variant flex justify-between items-center">
                      <div>
                        <p className="font-label-sm text-label-sm font-bold text-primary uppercase">
                          {det.hazard_type.replace(/_/g, ' ')}
                        </p>
                        <p className="font-body-md text-body-md text-xs text-on-surface-variant">
                          Cam: {det.camera_id} | Zone: {det.zone_id}
                        </p>
                      </div>
                      <span className="px-2 py-1 bg-secondary text-white font-mono text-xs rounded font-bold">
                        {(det.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-md">
              {baseCameras.map((cam) => {
                const latestEvent = detections.find(d => d.camera_id === cam.id || d.zone_id.includes(cam.id));
                return (
                  <div key={cam.id} className="bg-surface-container-lowest border border-outline-variant rounded overflow-hidden shadow-sm hover:border-primary transition-all">
                    <div className="w-full aspect-video bg-surface-container-high flex items-center justify-center relative">
                      <div className="w-full h-full bg-gradient-to-br from-surface-container to-surface-container-high flex flex-col items-center justify-center p-4 text-center">
                        <span className="material-symbols-outlined text-4xl text-on-surface-variant/40 mb-2">videocam</span>
                        <span className="text-on-surface-variant text-base font-bold">{cam.name}</span>
                        {latestEvent && (
                          <div className="mt-2 px-3 py-1 bg-secondary text-white rounded font-label-sm text-xs uppercase font-bold flex items-center gap-1">
                            <span className="material-symbols-outlined text-sm">search</span>
                            {latestEvent.hazard_type.replace(/_/g, ' ')} ({(latestEvent.confidence * 100).toFixed(0)}%)
                          </div>
                        )}
                      </div>
                      <div className="absolute top-2 right-2 w-3 h-3 bg-secondary rounded-full rec-indicator"></div>
                    </div>
                    <div className="p-4 flex justify-between items-center">
                      <div>
                        <h3 className="font-label-md text-label-md font-bold text-primary">{cam.name}</h3>
                        <p className="font-body-md text-body-md text-on-surface-variant text-xs mt-0.5">{cam.zone}</p>
                      </div>
                      <div className="flex items-center gap-1.5 bg-green-50 px-2.5 py-1 rounded border border-green-200">
                        <span className="w-2 h-2 rounded-full bg-green-500"></span>
                        <span className="font-label-sm text-xs text-green-700 font-semibold uppercase">Live AI</span>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
