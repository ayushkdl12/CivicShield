'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { db } from '@/lib/firebase';
import { collection, onSnapshot, query, orderBy, limit } from 'firebase/firestore';

export default function DispatchPage() {
  const [activeSOS, setActiveSOS] = useState<any[]>([]);

  useEffect(() => {
    try {
      const q = query(collection(db, 'alerts'), orderBy('timestamp', 'desc'), limit(10));
      const unsubscribe = onSnapshot(q, (snapshot) => {
        const alertsList = snapshot.docs.map((doc) => ({
          id: doc.id,
          ...doc.data(),
        }));
        setActiveSOS(alertsList);
      }, (err) => {
        console.error("Firestore snapshot error:", err);
      });
      return () => unsubscribe();
    } catch (e) {
      console.error("Firebase not configured:", e);
    }
  }, []);

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 lg:p-margin-desktop">
            {/* Page Header */}
            <div className="flex justify-between items-center mb-8 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Dispatch Center
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Real-time Emergency Dispatch
                </p>
              </div>
              <div className="flex gap-3">
                <button className="px-4 py-2 bg-secondary text-white font-label-md text-label-md uppercase rounded border-b-2 border-[#93000a] active:translate-y-0.5 hover:bg-secondary-container transition-all flex items-center gap-2">
                  <span className="material-symbols-outlined text-sm">e911_emergency</span>
                  Broadcast Alert
                </button>
              </div>
            </div>

            {/* Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-md">
              {/* Active Emergency Feed */}
              <div className="lg:col-span-2 space-y-4">
                <h2 className="font-headline-md text-headline-md text-primary uppercase flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary rec-indicator">cell_tower</span>
                  Active SOS Signals
                </h2>

                <div className="space-y-3">
                  {(activeSOS.length > 0 ? activeSOS : [
                    { id: '1', userName: 'John Doe', location: 'Block 4, Sector 7', time: 'Just Now', status: 'CRITICAL', unit: 'U-04' },
                    { id: '2', userName: 'Sarah Smith', location: 'Central Metro Stn', time: '3 mins ago', status: 'ELEVATED', unit: 'U-12' },
                    { id: '3', userName: 'Alex Johnson', location: 'Park Avenue 402', time: '12 mins ago', status: 'INVESTIGATING', unit: 'U-09' }
                  ]).map((item, idx) => (
                    <div
                      key={item.id || idx}
                      className="bg-surface-container-lowest border border-outline-variant rounded p-sm relative flex flex-col md:flex-row justify-between items-start md:items-center gap-4 hover:border-primary transition-all"
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 bg-secondary/10 text-secondary rounded flex items-center justify-center font-bold">
                          <span className="material-symbols-outlined">sos</span>
                        </div>
                        <div>
                          <h3 className="font-label-md text-label-md text-primary font-bold uppercase">{item.userName || item.title || 'Emergency Alarm'}</h3>
                          <p className="font-body-md text-body-md text-on-surface-variant text-sm flex items-center gap-1">
                            <span className="material-symbols-outlined text-xs">location_on</span>
                            {item.location || 'Coordinates Pending'}
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-3">
                        <span className="px-3 py-1 bg-secondary text-white font-label-sm text-[11px] uppercase rounded tracking-wider">
                          {item.status || 'CRITICAL'}
                        </span>
                        <button className="px-4 py-2 bg-primary text-on-primary font-label-sm text-label-sm uppercase rounded hover:bg-surface-container-highest hover:text-primary transition-colors flex items-center gap-1">
                          <span className="material-symbols-outlined text-sm">send</span>
                          Dispatch Unit
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Status Panel */}
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md space-y-6">
                <h2 className="font-headline-md text-headline-md text-primary uppercase border-b border-outline-variant pb-3">
                  Unit Status
                </h2>

                <div className="space-y-4">
                  {[
                    { unit: 'Unit 4A (Patrol)', status: 'EN ROUTE', battery: '94%', color: 'text-secondary' },
                    { unit: 'Unit 12B (Rapid)', status: 'STATIONARY', battery: '82%', color: 'text-primary' },
                    { unit: 'Unit 09 (Fire Rescue)', status: 'STANDBY', battery: '100%', color: 'text-on-surface-variant' }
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
