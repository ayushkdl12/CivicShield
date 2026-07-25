'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { db } from '@/lib/firebase';
import { collection, onSnapshot, query, orderBy } from 'firebase/firestore';

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<any[]>([]);

  useEffect(() => {
    try {
      const q = query(collection(db, 'incidents'), orderBy('timestamp', 'desc'));
      const unsubscribe = onSnapshot(q, (snapshot) => {
        setIncidents(snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })));
      }, (err) => {
        console.error("Firestore snapshot error:", err);
      });
      return () => unsubscribe();
    } catch (e) {
      console.error("Firebase not configured:", e);
    }
  }, []);

  const defaultIncidents = [
    { id: '1', title: 'Structure Fire - Commercial', location: '402 W 8th St', time: '14:28', severity: 'CRITICAL', unit: 'Unit 4A', desc: 'Multiple units responding to alarm signal.' },
    { id: '2', title: 'Vehicle Collision', location: 'I-95 Northbound, Mile 42', time: '14:15', severity: 'ELEVATED', unit: 'Unit 12B', desc: 'No injuries reported. Traffic control deployed.' },
    { id: '3', title: 'Noise Complaint', location: '1200 Block of Elm St', time: '13:50', severity: 'STANDARD', unit: 'Unit 09', desc: 'Loud music report resolved on site.' },
    { id: '4', title: 'Medical Emergency', location: '742 Evergreen Terrace', time: '13:10', severity: 'CRITICAL', unit: 'Unit 02', desc: 'Paramedics dispatched for cardiac distress.' }
  ];

  const list = incidents.length > 0 ? incidents : defaultIncidents;

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 lg:p-margin-desktop">
            <div className="flex justify-between items-center mb-8 border-b-2 border-primary pb-4">
              <div>
                <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                  Incident Reports
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  Log of Active & Historical Emergency Incidents
                </p>
              </div>
              <button className="px-4 py-2 bg-primary text-white font-label-md text-label-md uppercase rounded hover:bg-surface-container-highest hover:text-primary transition-all flex items-center gap-2">
                <span className="material-symbols-outlined text-sm">filter_list</span>
                Filter Logs
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-md">
              {list.map((item) => (
                <div key={item.id} className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden flex flex-col justify-between">
                  <div className="absolute top-0 left-0 w-1 h-full bg-secondary"></div>
                  <div>
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-headline-md text-headline-md text-primary font-bold">{item.title}</h3>
                      <span className="font-label-sm text-label-sm text-secondary font-bold">{item.time || 'RECENT'}</span>
                    </div>
                    <p className="font-body-md text-body-md text-on-surface-variant mb-3">{item.desc || item.location}</p>
                  </div>
                  <div className="flex justify-between items-center pt-3 border-t border-surface-variant">
                    <span className="px-2 py-0.5 bg-secondary text-white font-label-sm text-[10px] uppercase rounded">
                      {item.severity || 'ACTIVE'}
                    </span>
                    <span className="font-label-sm text-label-sm text-on-surface-variant uppercase">{item.unit || 'UNASSIGNED'}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
