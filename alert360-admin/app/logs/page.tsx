'use client';

import React from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function LogsPage() {
  const logs = [
    { id: '1', timestamp: '14:32:01 PST', event: 'SYS_AUTH_SUCCESS', details: 'Operator #482 signed in', severity: 'INFO' },
    { id: '2', timestamp: '14:28:15 PST', event: 'SOS_SIGNAL_RECEIVED', details: 'Alert ID #902 triggered at 402 W 8th St', severity: 'CRITICAL' },
    { id: '3', timestamp: '14:15:30 PST', event: 'UNIT_DISPATCH_ACK', details: 'Unit 12B acknowledged assignment', severity: 'NOTICE' },
    { id: '4', timestamp: '13:58:11 PST', event: 'DB_SYNC_COMPLETE', details: 'Real-time telemetry synchronized with cloud', severity: 'INFO' }
  ];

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
                  System Logs
                </h1>
                <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                  System Audit Trail
                </p>
              </div>
            </div>

            <div className="bg-surface-container-lowest border border-outline-variant rounded p-md font-mono text-sm space-y-3">
              {logs.map((log) => (
                <div key={log.id} className="flex flex-col md:flex-row justify-between border-b border-surface-variant pb-2">
                  <div className="flex gap-4">
                    <span className="text-on-surface-variant">{log.timestamp}</span>
                    <span className="font-bold text-primary">{log.event}</span>
                    <span className="text-on-surface-variant">{log.details}</span>
                  </div>
                  <span className={`font-bold ${log.severity === 'CRITICAL' ? 'text-secondary' : 'text-primary'}`}>
                    [{log.severity}]
                  </span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
