'use client';

import React from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function SettingsPage() {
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
                  System Settings
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  System Configuration
                </p>
              </div>
            </div>

            <div className="bg-surface-container-lowest border border-outline-variant rounded p-md space-y-6 max-w-3xl">
              <div>
                <h3 className="font-headline-md text-headline-md text-primary uppercase mb-2">Firebase Backend</h3>
                <p className="font-body-md text-body-md text-on-surface-variant mb-4">
                  Shared real-time data connection for Mobile (Flutter) and Web (Next.js).
                </p>
                <div className="p-sm bg-surface-container border border-outline-variant rounded font-mono text-xs text-primary space-y-1">
                  <p>PROJECT_ID: alert360-ef4df</p>
                  <p>STATUS: CONNECTED</p>
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
