'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function DashboardPage() {
  const [time, setTime] = useState('14:32:04 UTC');

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      const timeString = now.toLocaleTimeString('en-US', { hour12: false }) + ' UTC';
      setTime(timeString);
    };
    const interval = setInterval(updateClock, 1000);
    updateClock();
    return () => clearInterval(interval);
  }, []);

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full bg-[#0b0f17] text-slate-100">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-[#0b0f17] hardware-grid">
          <AdminHeader />
          <div className="flex-1 overflow-y-auto p-6 lg:p-8 space-y-6">
            
            {/* Live Telemetry Status Banner */}
            <div className="glass-panel border-red-500/30 rounded-lg p-4 flex flex-wrap items-center justify-between gap-4 shadow-xl">
              <div className="flex items-center gap-3">
                <div className="relative flex items-center justify-center">
                  <span className="w-3 h-3 bg-red-500 rounded-full animate-ping absolute"></span>
                  <span className="w-3 h-3 bg-red-500 rounded-full relative"></span>
                </div>
                <div>
                  <span className="font-mono text-xs font-bold text-red-400 uppercase tracking-widest block">TACTICAL SURVEILLANCE & AI MONITORING ONLINE</span>
                  <span className="text-[11px] text-slate-400">YOLOv11 Threat Engine Active • CCTV Streams Synced</span>
                </div>
              </div>
              <div className="flex items-center gap-4 font-mono text-xs text-slate-400">
                <div className="bg-slate-900/80 px-3 py-1.5 rounded border border-slate-800 flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
                  LATENCY: <span className="text-emerald-400 font-bold">14ms</span>
                </div>
                <div className="bg-slate-900/80 px-3 py-1.5 rounded border border-slate-800">
                  SYS.TIME: <span className="text-white font-bold">{time}</span>
                </div>
              </div>
            </div>

            {/* Key Emergency Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
              
              {/* Active SOS Alarms */}
              <div className="glass-panel-danger rounded-xl p-5 relative overflow-hidden shadow-lg border border-red-500/40">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-bold text-red-400 uppercase tracking-wider">Active SOS Alarms</span>
                  <span className="material-symbols-outlined text-red-500 animate-bounce">sos</span>
                </div>
                <div className="text-4xl font-extrabold text-white mb-1 font-mono tracking-tight">18</div>
                <div className="flex items-center gap-1.5 text-xs text-red-400 font-semibold">
                  <span className="material-symbols-outlined text-sm">warning</span>
                  <span>4 High-Priority Dispatches</span>
                </div>
              </div>

              {/* Live AI Detections */}
              <div className="glass-panel rounded-xl p-5 relative overflow-hidden shadow-lg border border-amber-500/30">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-bold text-amber-400 uppercase tracking-wider">AI CCTV Detections</span>
                  <span className="material-symbols-outlined text-amber-400">videocam</span>
                </div>
                <div className="text-4xl font-extrabold text-white mb-1 font-mono tracking-tight">42</div>
                <div className="flex items-center gap-1.5 text-xs text-amber-400 font-semibold">
                  <span className="material-symbols-outlined text-sm">precision_manufacturing</span>
                  <span>Weapons & Aggression Detected</span>
                </div>
              </div>

              {/* Response Time */}
              <div className="glass-panel rounded-xl p-5 relative overflow-hidden shadow-lg border border-slate-800">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">Avg Response Time</span>
                  <span className="material-symbols-outlined text-blue-400">timer</span>
                </div>
                <div className="text-4xl font-extrabold text-white mb-1 font-mono tracking-tight">3m 14s</div>
                <div className="flex items-center gap-1.5 text-xs text-emerald-400 font-semibold">
                  <span className="material-symbols-outlined text-sm">trending_down</span>
                  <span>-42s faster than benchmark</span>
                </div>
              </div>

              {/* Units Available */}
              <div className="glass-panel rounded-xl p-5 relative overflow-hidden shadow-lg border border-slate-800">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">Deployed Units</span>
                  <span className="material-symbols-outlined text-emerald-400">local_police</span>
                </div>
                <div className="text-4xl font-extrabold text-white mb-1 font-mono tracking-tight">94 / 120</div>
                <div className="w-full bg-slate-800 h-1.5 rounded-full mt-3 overflow-hidden">
                  <div className="bg-emerald-500 h-full rounded-full" style={{ width: '78%' }}></div>
                </div>
              </div>

            </div>

            {/* Asymmetric Command Workspace */}
            <div className="grid-asymmetric">
              
              {/* Incident Telemetry List */}
              <div className="flex flex-col gap-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <h2 className="text-base font-bold text-white uppercase tracking-wider flex items-center gap-2">
                    <span className="material-symbols-outlined text-red-500">campaign</span>
                    Active Critical Incidents
                  </h2>
                  <span className="text-xs text-slate-400 font-mono">LIVE FEED</span>
                </div>

                <div className="space-y-3">
                  {/* Incident Item 1 */}
                  <div className="glass-panel p-4 rounded-lg border-l-4 border-l-red-500 border-slate-800 hover:border-red-500/50 transition-all flex items-start gap-3.5">
                    <div className="w-9 h-9 rounded bg-red-500/20 text-red-400 flex items-center justify-center shrink-0">
                      <span className="material-symbols-outlined">gavel</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <h3 className="text-sm font-bold text-white truncate">Weapon Detected in Public Square</h3>
                        <span className="text-xs font-mono text-red-400 font-bold">14:28</span>
                      </div>
                      <p className="text-xs text-slate-400 mb-2">Firearm detected on CCTV Cam #04 (Sector 7B). Confidence: 94%</p>
                      <div className="flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-red-500/20 text-red-400 border border-red-500/30">CRITICAL</span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-semibold text-slate-300 bg-slate-800">Cam 04</span>
                      </div>
                    </div>
                  </div>

                  {/* Incident Item 2 */}
                  <div className="glass-panel p-4 rounded-lg border-l-4 border-l-amber-500 border-slate-800 hover:border-amber-500/50 transition-all flex items-start gap-3.5">
                    <div className="w-9 h-9 rounded bg-amber-500/20 text-amber-400 flex items-center justify-center shrink-0">
                      <span className="material-symbols-outlined">sports_mma</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <h3 className="text-sm font-bold text-white truncate">Aggressive Pose Detected</h3>
                        <span className="text-xs font-mono text-slate-400">14:15</span>
                      </div>
                      <p className="text-xs text-slate-400 mb-2">Physical altercation detected near Transit Hub Gate 2.</p>
                      <div className="flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-amber-500/20 text-amber-400 border border-amber-500/30">HIGH RISK</span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-semibold text-slate-300 bg-slate-800">Unit 12B Dispatch</span>
                      </div>
                    </div>
                  </div>

                  {/* Incident Item 3 */}
                  <div className="glass-panel p-4 rounded-lg border-l-4 border-l-blue-500 border-slate-800 hover:border-blue-500/50 transition-all flex items-start gap-3.5">
                    <div className="w-9 h-9 rounded bg-blue-500/20 text-blue-400 flex items-center justify-center shrink-0">
                      <span className="material-symbols-outlined">sos</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between mb-1">
                        <h3 className="text-sm font-bold text-white truncate">Citizen SOS Emergency Signal</h3>
                        <span className="text-xs font-mono text-slate-400">13:50</span>
                      </div>
                      <p className="text-xs text-slate-400 mb-2">One-tap mobile SOS trigger at (37.7749, -122.4194).</p>
                      <div className="flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-blue-500/20 text-blue-400 border border-blue-500/30">SOS SIGNAL</span>
                      </div>
                    </div>
                  </div>

                </div>
              </div>

              {/* Tactical Command View (Right Panel) */}
              <div className="glass-panel rounded-xl p-5 border border-slate-800 flex flex-col justify-between h-full min-h-[420px]">
                <div>
                  <div className="flex items-center justify-between mb-4 pb-3 border-b border-slate-800">
                    <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                      <span className="material-symbols-outlined text-emerald-400">radar</span>
                      Active Tactical Sectors
                    </h3>
                    <span className="text-xs text-emerald-400 font-mono">4 ZONES MONITORED</span>
                  </div>

                  <div className="grid grid-cols-2 gap-3 mb-4">
                    <div className="bg-slate-900/90 p-3.5 rounded border border-slate-800">
                      <span className="text-[11px] text-slate-400 font-mono block">SECTOR A - DOWNTOWN</span>
                      <span className="text-lg font-bold text-white">12 Cameras</span>
                      <span className="text-[10px] text-emerald-400 font-semibold block mt-1">● Clear</span>
                    </div>
                    <div className="bg-red-500/10 p-3.5 rounded border border-red-500/30">
                      <span className="text-[11px] text-red-400 font-mono block">SECTOR B - TRANSIT HUB</span>
                      <span className="text-lg font-bold text-white">8 Cameras</span>
                      <span className="text-[10px] text-red-400 font-semibold block mt-1">● Threat Detected</span>
                    </div>
                    <div className="bg-slate-900/90 p-3.5 rounded border border-slate-800">
                      <span className="text-[11px] text-slate-400 font-mono block">SECTOR C - PLAZA PARK</span>
                      <span className="text-lg font-bold text-white">16 Cameras</span>
                      <span className="text-[10px] text-emerald-400 font-semibold block mt-1">● Clear</span>
                    </div>
                    <div className="bg-slate-900/90 p-3.5 rounded border border-slate-800">
                      <span className="text-[11px] text-slate-400 font-mono block">SECTOR D - NORTH COMMERCE</span>
                      <span className="text-lg font-bold text-white">10 Cameras</span>
                      <span className="text-[10px] text-emerald-400 font-semibold block mt-1">● Clear</span>
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-800 flex items-center justify-between text-xs text-slate-400 font-mono">
                  <span>SYSTEM VERSION: v2.4.0-TACTICAL</span>
                  <span className="text-emerald-400">LATENCY: OK</span>
                </div>
              </div>

            </div>

          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
