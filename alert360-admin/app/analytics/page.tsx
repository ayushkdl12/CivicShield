'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { db } from '@/lib/firebase';
import { collection, onSnapshot } from 'firebase/firestore';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#3b82f6', '#ef4444', '#f59e0b'];

export default function AnalyticsPage() {
  const [totalAlerts, setTotalAlerts] = useState(0);
  const [totalIncidents, setTotalIncidents] = useState(0);
  const [totalUsers, setTotalUsers] = useState(0);
  const [alertTypeData, setAlertTypeData] = useState([
    { name: 'SOS Alerts', value: 0 },
    { name: 'Incidents', value: 0 },
    { name: 'System Alerts', value: 0 },
  ]);

  useEffect(() => {
    if (!db) return;

    const unsubAlerts = onSnapshot(collection(db, 'alerts'), (snap) => {
      setTotalAlerts(snap.size);
      const sos = snap.docs.filter(d => d.data().alertType === 'SOS').length;
      setAlertTypeData(prev => [
        { name: 'SOS Alerts', value: sos },
        { name: 'Incidents', value: snap.size - sos },
        prev[2],
      ]);
    }, () => {});

    const unsubIncidents = onSnapshot(collection(db, 'incidents'), (snap) => {
      setTotalIncidents(snap.size);
      setAlertTypeData(prev => [
        prev[0],
        prev[1],
        { name: 'Incidents', value: snap.size },
      ]);
    }, () => {});

    const unsubUsers = onSnapshot(collection(db, 'users'), (snap) => {
      setTotalUsers(snap.size);
    }, () => {});

    return () => {
      unsubAlerts();
      unsubIncidents();
      unsubUsers();
    };
  }, []);

  const chartData = [
    { name: 'Alerts', count: totalAlerts },
    { name: 'Incidents', count: totalIncidents },
    { name: 'Users', count: totalUsers },
  ];

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="Analytics" />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6">
            <div className="mb-8 border-b-2 border-primary pb-4">
              <h1 className="font-headline-lg text-headline-lg text-primary uppercase tracking-tight">
                Analytics
              </h1>
              <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-wider mt-1">
                System insights and statistics
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-md mb-8">
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-primary"></div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase">Total Alerts</p>
                <p className="font-display-lg text-display-lg text-primary mt-2">{totalAlerts}</p>
              </div>
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-secondary"></div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase">Total Incidents</p>
                <p className="font-display-lg text-display-lg text-primary mt-2">{totalIncidents}</p>
              </div>
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-outline"></div>
                <p className="font-label-sm text-label-sm text-on-surface-variant uppercase">Registered Users</p>
                <p className="font-display-lg text-display-lg text-primary mt-2">{totalUsers}</p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-md">
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md">
                <h3 className="font-headline-md text-headline-md text-primary uppercase mb-4">Overview</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Area type="monotone" dataKey="count" fill="#3b82f6" stroke="#3b82f6" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md">
                <h3 className="font-headline-md text-headline-md text-primary uppercase mb-4">Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie data={alertTypeData} cx="50%" cy="50%" labelLine={false} label>
                      {alertTypeData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
