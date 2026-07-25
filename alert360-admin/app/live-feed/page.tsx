'use client';

import React from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';

const cameras = [
  { id: 1, name: 'Zone 4 - Transit Hub', zone: 'Central Station' },
  { id: 2, name: 'Zone 1 - Central Park', zone: 'Park Avenue' },
  { id: 3, name: 'Zone 2 - Main Plaza', zone: 'Downtown' },
  { id: 4, name: 'Zone 3 - Highway Monitor', zone: 'I-95 Northbound' },
  { id: 5, name: 'Zone 5 - Residential', zone: 'Elm Street Block' },
  { id: 6, name: 'Zone 6 - Commercial', zone: '8th Street Corridor' },
];

export default function LiveFeedPage() {
  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Live Feed" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6">
            <div className="mb-8 border-b-2 border-primary pb-4">
              <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                Live CCTV Feed
              </h1>
              <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                Monitor camera feeds from registered zones
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-md">
              {cameras.map((cam) => (
                <div key={cam.id} className="bg-surface-container-lowest border border-outline-variant rounded overflow-hidden">
                  <div className="w-full aspect-video bg-surface-container-high flex items-center justify-center relative">
                    <div className="w-full h-full bg-gradient-to-br from-surface-container to-surface-container-high flex items-center justify-center">
                      <span className="text-on-surface-variant text-lg font-bold">{cam.name}</span>
                    </div>
                    <div className="absolute top-2 right-2 w-3 h-3 bg-secondary rounded-full rec-indicator"></div>
                  </div>
                  <div className="p-4">
                    <h3 className="font-label-md text-label-md font-bold text-primary">{cam.name}</h3>
                    <p className="font-body-md text-body-md text-on-surface-variant text-sm mt-1">{cam.zone}</p>
                    <div className="mt-3 flex items-center gap-1">
                      <span className="w-2 h-2 rounded-full bg-green-500"></span>
                      <span className="font-label-sm text-label-sm text-green-600 font-medium">Live</span>
                    </div>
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
