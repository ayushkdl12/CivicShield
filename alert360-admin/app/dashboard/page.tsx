'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function DashboardPage() {
  const [time, setTime] = useState('14:32:04 PST');

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      const timeString = now.toLocaleTimeString('en-US', { hour12: false }) + ' PST';
      setTime(timeString);
    };
    const interval = setInterval(updateClock, 1000);
    updateClock();
    return () => clearInterval(interval);
  }, []);

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader />
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 lg:p-margin-desktop">
            <div className="flex items-center justify-between mb-8 bg-surface-container-lowest border border-outline-variant rounded p-sm relative overflow-hidden shadow-sm">
              <div className="flex items-center gap-4">
                <div className="w-3 h-3 bg-secondary rounded-full rec-indicator"></div>
                <span className="font-label-md text-label-md uppercase tracking-widest text-secondary font-bold">Live Monitoring Active</span>
              </div>
              <div className="font-label-sm text-label-sm text-on-surface-variant font-mono">
                SYS.TIME: <span id="clock">{time}</span>
              </div>
            </div>

            {/* Key Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-md mb-8">
              {/* Metric 1 */}
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-primary"></div>
                <div className="flex justify-between items-start mb-2">
                  <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Total Incidents (24h)</span>
                  <span className="material-symbols-outlined text-outline">assessment</span>
                </div>
                <div className="font-display-lg text-display-lg text-primary mb-1">1,402</div>
                <div className="flex items-center gap-1 font-label-sm text-label-sm text-tertiary-container">
                  <span className="material-symbols-outlined text-[16px]">trending_up</span>
                  <span>+12% vs prior</span>
                </div>
              </div>

              {/* Metric 2: Critical SOS */}
              <div className="bg-[#ba1a1a]/10 border border-secondary rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-secondary"></div>
                <div className="flex justify-between items-start mb-2">
                  <span className="font-label-sm text-label-sm text-secondary uppercase tracking-wider font-bold">Active SOS Alarms</span>
                  <span className="material-symbols-outlined text-secondary rec-indicator">cell_tower</span>
                </div>
                <div className="font-display-lg text-display-lg text-secondary mb-1">24</div>
                <div className="flex items-center gap-1 font-label-sm text-label-sm text-secondary">
                  <span className="material-symbols-outlined text-[16px]">warning</span>
                  <span>Requires Immediate Action</span>
                </div>
              </div>

              {/* Metric 3 */}
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-outline"></div>
                <div className="flex justify-between items-start mb-2">
                  <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Avg Response Time</span>
                  <span className="material-symbols-outlined text-outline">timer</span>
                </div>
                <div className="font-display-lg text-display-lg text-primary mb-1">4m 12s</div>
                <div className="flex items-center gap-1 font-label-sm text-label-sm text-on-primary-container">
                  <span className="material-symbols-outlined text-[16px]">trending_down</span>
                  <span>-30s improvement</span>
                </div>
              </div>

              {/* Metric 4 */}
              <div className="bg-surface-container-lowest border border-outline-variant rounded p-md relative overflow-hidden">
                <div className="absolute top-0 left-0 w-1 h-full bg-[#1a1c1e]"></div>
                <div className="flex justify-between items-start mb-2">
                  <span className="font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider">Available Units</span>
                  <span className="material-symbols-outlined text-outline">local_police</span>
                </div>
                <div className="font-display-lg text-display-lg text-primary mb-1">86/120</div>
                <div className="w-full bg-surface-variant h-1 mt-2">
                  <div className="bg-primary h-1" style={{ width: '72%' }}></div>
                </div>
              </div>
            </div>

            {/* Asymmetric Layout Area */}
            <div className="grid-asymmetric">
              {/* Recent Incident Feed (Left Block) */}
              <div className="flex flex-col gap-4">
                <div className="flex items-center justify-between border-b-2 border-primary pb-2">
                  <h2 className="font-headline-md text-headline-md text-primary uppercase">Recent Incidents</h2>
                  <button className="font-label-sm text-label-sm text-on-surface-variant hover:text-primary uppercase flex items-center">
                    Filter <span className="material-symbols-outlined text-sm ml-1">filter_list</span>
                  </button>
                </div>
                <div className="space-y-0 border border-outline-variant rounded bg-surface-container-lowest overflow-hidden">
                  {/* List Item 1: High Priority */}
                  <div className="flex items-start gap-4 p-sm border-b border-outline-variant hover:bg-surface-container-low transition-colors relative group">
                    <div className="absolute left-0 top-0 bottom-0 w-1 bg-secondary"></div>
                    <div className="bg-secondary/10 text-secondary p-2 rounded">
                      <span className="material-symbols-outlined">local_fire_department</span>
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between items-start mb-1">
                        <h3 className="font-label-md text-label-md text-primary">Structure Fire - Commercial</h3>
                        <span className="font-label-sm text-label-sm text-secondary font-bold">14:28</span>
                      </div>
                      <p className="font-body-md text-body-md text-on-surface-variant text-sm mb-2">402 W 8th St. Multiple units responding.</p>
                      <div className="flex gap-2">
                        <span className="px-2 py-0.5 bg-secondary text-white font-label-sm text-[10px] uppercase rounded-sm tracking-wider">Critical</span>
                        <span className="px-2 py-0.5 bg-surface-variant text-on-surface-variant font-label-sm text-[10px] uppercase rounded-sm">Unit 4A</span>
                      </div>
                    </div>
                  </div>

                  {/* List Item 2 */}
                  <div className="flex items-start gap-4 p-sm border-b border-outline-variant hover:bg-surface-container-low transition-colors relative">
                    <div className="absolute left-0 top-0 bottom-0 w-1 bg-[#d86100]"></div>
                    <div className="bg-[#d86100]/10 text-[#d86100] p-2 rounded">
                      <span className="material-symbols-outlined">car_crash</span>
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between items-start mb-1">
                        <h3 className="font-label-md text-label-md text-primary">Vehicle Collision</h3>
                        <span className="font-label-sm text-label-sm text-on-surface-variant">14:15</span>
                      </div>
                      <p className="font-body-md text-body-md text-on-surface-variant text-sm mb-2">I-95 Northbound, Mile 42. No injuries reported.</p>
                      <div className="flex gap-2">
                        <span className="px-2 py-0.5 bg-[#d86100] text-white font-label-sm text-[10px] uppercase rounded-sm tracking-wider">Elevated</span>
                      </div>
                    </div>
                  </div>

                  {/* List Item 3 */}
                  <div className="flex items-start gap-4 p-sm hover:bg-surface-container-low transition-colors relative">
                    <div className="absolute left-0 top-0 bottom-0 w-1 bg-outline"></div>
                    <div className="bg-surface-variant text-on-surface-variant p-2 rounded">
                      <span className="material-symbols-outlined">noise_aware</span>
                    </div>
                    <div className="flex-1">
                      <div className="flex justify-between items-start mb-1">
                        <h3 className="font-label-md text-label-md text-primary">Noise Complaint</h3>
                        <span className="font-label-sm text-label-sm text-on-surface-variant">13:50</span>
                      </div>
                      <p className="font-body-md text-body-md text-on-surface-variant text-sm mb-2">1200 Block of Elm St.</p>
                      <div className="flex gap-2">
                        <span className="px-2 py-0.5 border border-outline text-on-surface-variant font-label-sm text-[10px] uppercase rounded-sm tracking-wider">Standard</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Live Map Interface (Right Block) */}
              <div className="flex flex-col h-full min-h-[500px]">
                <div className="flex items-center justify-between border-b-2 border-primary pb-2 mb-4">
                  <h2 className="font-headline-md text-headline-md text-primary uppercase flex items-center gap-2">
                    <span className="material-symbols-outlined">my_location</span>
                    Unit Deployment
                  </h2>
                  <div className="flex gap-2">
                    <button className="px-3 py-1 bg-surface-container-highest border border-outline-variant font-label-sm text-label-sm uppercase hover:bg-primary hover:text-white transition-colors">Traffic</button>
                    <button className="px-3 py-1 bg-primary text-white border border-primary font-label-sm text-label-sm uppercase">Units</button>
                  </div>
                </div>
                <div className="relative flex-1 border-2 border-[#1a1c1e] rounded overflow-hidden bg-surface-container-high group">
                  <div
                    className="absolute inset-0 bg-cover bg-center grayscale opacity-80 mix-blend-multiply transition-transform duration-1000 group-hover:scale-105"
                    style={{
                      backgroundImage: "url('https://www.gstatic.com/labs-code/stitch/stitch-placeholder-300x300.svg')"
                    }}
                  ></div>
                  <div className="absolute inset-0 scanline z-10"></div>
                  
                  {/* Map HUD Elements */}
                  <div className="absolute top-4 left-4 z-20 flex flex-col gap-2">
                    <div className="bg-primary/90 backdrop-blur text-white px-3 py-2 font-mono text-xs border border-outline">
                      GRID: 44.A7.X
                    </div>
                    <div className="bg-primary/90 backdrop-blur text-white px-3 py-2 font-mono text-xs border border-outline">
                      ZOOM: 1.4x
                    </div>
                  </div>

                  {/* Map Markers */}
                  <div className="absolute top-1/3 left-1/4 z-20 flex flex-col items-center">
                    <div className="w-4 h-4 bg-secondary rounded-full border-2 border-white rec-indicator"></div>
                    <div className="mt-1 bg-primary/80 backdrop-blur text-white px-2 py-0.5 font-label-sm text-[10px] uppercase">Fire: 402 W 8th</div>
                  </div>
                  <div className="absolute top-1/2 left-2/3 z-20 flex items-center gap-1">
                    <span className="material-symbols-outlined text-primary text-xl drop-shadow-md">local_police</span>
                    <div className="bg-white/90 border border-outline px-1.5 py-0.5 font-label-sm text-[10px] font-bold text-primary">U-4A</div>
                  </div>
                  <div className="absolute bottom-1/4 right-1/4 z-20 flex items-center gap-1">
                    <span className="material-symbols-outlined text-primary text-xl drop-shadow-md">local_police</span>
                    <div className="bg-white/90 border border-outline px-1.5 py-0.5 font-label-sm text-[10px] font-bold text-primary">U-12B</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
