'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { fetchIncidents, updateIncidentStatus, BackendIncident } from '@/lib/api';

export default function DispatchPage() {
  const [incidents, setIncidents] = useState<BackendIncident[]>([]);
  const [loading, setLoading] = useState(true);
  const [notification, setNotification] = useState('');

  const loadBackendData = async () => {
    setLoading(true);
    const data = await fetchIncidents();
    setIncidents(data);
    setLoading(false);
  };

  useEffect(() => {
    loadBackendData();
    const interval = setInterval(loadBackendData, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleDispatch = async (id: string) => {
    const success = await updateIncidentStatus(id, 'dispatched');
    if (success) {
      setNotification(`Emergency Unit Dispatched for Incident #${id.slice(0, 8)}`);
      loadBackendData();
    } else {
      setNotification(`Dispatch status update failed.`);
    }
  };

  const defaultSignals = [
    { id: 'inc-01', type: 'hazard', description: 'CCTV Auto-detected Aggressive Pose', status: 'submitted', lat: 27.71, lng: 85.32 },
    { id: 'inc-02', type: 'hazard', description: 'Weapon Detection Alert (Gun detected)', status: 'submitted', lat: 27.72, lng: 85.31 },
  ];

  const activeFeeds = incidents.length > 0 ? incidents : defaultSignals;

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Dispatch" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 lg:p-margin-desktop">
            
            {/* Page Header */}
            <div className="flex justify-between items-center mb-8 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Real-Time Dispatch Center
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Monitor active signals, dispatch emergency units, & manage regional responses
                </p>
              </div>
              <button 
                onClick={loadBackendData}
                className="px-4 py-2 bg-secondary text-white font-label-md text-label-md uppercase rounded border-b-2 border-[#93000a] active:translate-y-0.5 hover:bg-secondary-container transition-all flex items-center gap-2 font-bold"
              >
                <span className="material-symbols-outlined text-sm">refresh</span>
                Refresh Feed
              </button>
            </div>

            {notification && (
              <div className="mb-6 p-4 bg-orange-100 border border-orange-300 text-orange-900 rounded font-label-md flex justify-between items-center">
                <span>{notification}</span>
                <button onClick={() => setNotification('')} className="font-bold">✕</button>
              </div>
            )}

            {/* Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-md">
              {/* Active Emergency Feed */}
              <div className="lg:col-span-2 space-y-4">
                <h2 className="font-headline-md text-headline-md text-primary uppercase flex items-center gap-2 font-bold">
                  <span className="material-symbols-outlined text-secondary rec-indicator">cell_tower</span>
                  Active Backend Emergency Signals ({activeFeeds.length})
                </h2>

                <div className="space-y-3">
                  {activeFeeds.map((item) => (
                    <div
                      key={item.id}
                      className="bg-surface-container-lowest border border-outline-variant rounded p-sm relative flex flex-col md:flex-row justify-between items-start md:items-center gap-4 hover:border-primary transition-all shadow-sm"
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-secondary/10 text-secondary rounded flex items-center justify-center font-bold">
                          <span className="material-symbols-outlined text-2xl">sos</span>
                        </div>
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="font-label-md text-label-md text-primary font-bold uppercase">
                              #{item.id.slice(0, 8)} - {item.type.replace(/_/g, ' ')}
                            </h3>
                          </div>
                          <p className="font-body-md text-body-md text-on-surface-variant text-sm mt-0.5">
                            {item.description || 'Active alert'}
                          </p>
                          <p className="font-mono text-xs text-on-surface-variant/70 mt-1">
                            GPS: ({item.lat || 0}, {item.lng || 0})
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-3">
                        <span className={`px-3 py-1 text-white font-label-sm text-[11px] uppercase rounded tracking-wider font-bold ${
                          item.status === 'dispatched' ? 'bg-orange-600' :
                          item.status === 'transferred' ? 'bg-blue-600' : 'bg-secondary'
                        }`}>
                          {item.status}
                        </span>

                        {item.status !== 'dispatched' && (
                          <button 
                            onClick={() => handleDispatch(item.id)}
                            className="px-4 py-2 bg-primary text-on-primary font-label-sm text-label-sm uppercase rounded hover:bg-surface-container-highest hover:text-primary transition-colors flex items-center gap-1 font-bold"
                          >
                            <span className="material-symbols-outlined text-sm">send</span>
                            Dispatch Unit
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Status Panel */}
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md space-y-6">
                <h2 className="font-headline-md text-headline-md text-primary uppercase border-b border-outline-variant pb-3 font-bold">
                  Active Units & Organization Hub
                </h2>

                <div className="space-y-4">
                  {[
                    { unit: 'Unit 4A (Patrol - Law Enforcement)', status: 'ACTIVE', battery: '94%', color: 'text-secondary' },
                    { unit: 'Unit 12B (Rapid Medical Response)', status: 'EN ROUTE', battery: '82%', color: 'text-primary' },
                    { unit: 'Unit 09 (Fire & Rescue Squad)', status: 'STANDBY', battery: '100%', color: 'text-on-surface-variant' }
                  ].map((unit, i) => (
                    <div key={i} className="flex justify-between items-center border-b border-surface-variant pb-3">
                      <div>
                        <p className="font-label-md text-label-md font-bold text-primary">{unit.unit}</p>
                        <p className={`font-label-sm text-label-sm ${unit.color} uppercase font-semibold`}>{unit.status}</p>
                      </div>
                      <span className="font-mono text-xs text-on-surface-variant">BAT: {unit.battery}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
