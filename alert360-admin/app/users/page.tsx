'use client';

import React, { useEffect, useState } from 'react';
import Sidebar from '@/components/Sidebar';
import AdminHeader from '@/components/AdminHeader';
import ProtectedRoute from '@/components/ProtectedRoute';
import { db } from '@/lib/firebase';
import { collection, onSnapshot } from 'firebase/firestore';

export default function UsersPage() {
  const [users, setUsers] = useState<any[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [sectorFilter, setSectorFilter] = useState('All Sectors');
  const [riskFilter, setRiskFilter] = useState('All Risk Levels');

  useEffect(() => {
    try {
      if (!db) return;
      const unsubscribe = onSnapshot(collection(db, 'users'), (snapshot) => {
        setUsers(snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })));
      }, (err) => {
        console.error("Firestore snapshot error:", err);
      });
      return () => unsubscribe();
    } catch (e) {
      console.error("Firebase not configured:", e);
    }
  }, []);

  const defaultUsers = [
    {
      id: 'OP-7492-A',
      name: 'Jane Smith',
      initials: 'JS',
      clearance: 'Level 3 Clearance',
      agency: 'Metro Police Dept.',
      sector: 'Public Safety',
      status: 'ID VERIFIED',
      statusType: 'verified',
      lastActive: '14:32 PST',
      lastActiveSub: 'Today'
    },
    {
      id: 'OP-8821-X',
      name: 'Marcus Ray',
      initials: 'MR',
      clearance: 'Level 1 Clearance',
      agency: 'Independent Contractor',
      sector: 'Civilian Operator',
      status: 'RED FLAG',
      statusType: 'redflag',
      lastActive: '02:15 PST',
      lastActiveSub: '2 Days Ago'
    },
    {
      id: 'OP-9910-P',
      name: 'Amanda Lee',
      initials: 'AL',
      clearance: 'Clearance Pending',
      agency: 'City Medical',
      sector: 'Healthcare',
      status: 'PENDING REVIEW',
      statusType: 'pending',
      lastActive: '--',
      lastActiveSub: 'Never Logged In'
    }
  ];

  const rawList = users.length > 0 ? users : defaultUsers;

  const filteredList = rawList.filter((item) => {
    const matchesSearch =
      (item.name || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
      (item.id || '').toLowerCase().includes(searchTerm.toLowerCase()) ||
      (item.agency || '').toLowerCase().includes(searchTerm.toLowerCase());

    const matchesSector = sectorFilter === 'All Sectors' || item.sector === sectorFilter;

    let matchesRisk = true;
    if (riskFilter === 'Red Flag') matchesRisk = item.statusType === 'redflag';
    else if (riskFilter === 'Low Risk') matchesRisk = item.statusType === 'verified';
    else if (riskFilter === 'Moderate') matchesRisk = item.statusType === 'pending';

    return matchesSearch && matchesSector && matchesRisk;
  });

  return (
    <ProtectedRoute>
      <div className="flex overflow-hidden h-screen w-full">
        <Sidebar />
        <main className="flex-1 ml-64 flex flex-col h-full bg-surface hardware-grid">
          <AdminHeader title="User Records Management" />
          
          <div className="flex-1 overflow-y-auto p-margin-desktop p-6 flex flex-col gap-md">
            
            {/* Toolbar */}
            <section className="flex flex-col lg:flex-row justify-between gap-sm items-start lg:items-center bg-surface-container-lowest p-sm border border-outline-variant rounded shadow-sm">
              <div className="flex flex-wrap items-center gap-sm w-full lg:w-auto">
                
                {/* Search */}
                <div className="relative flex-grow lg:flex-grow-0 lg:w-80">
                  <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant text-[20px]">search</span>
                  <input
                    className="w-full pl-10 pr-4 py-2 bg-transparent border border-outline-variant focus:border-primary focus:ring-1 focus:ring-primary font-body-md text-body-md rounded placeholder:text-outline outline-none transition-all"
                    placeholder="Search by name, ID, or agency..."
                    type="text"
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                  />
                </div>

                {/* Sector Filter */}
                <div className="relative">
                  <select
                    value={sectorFilter}
                    onChange={(e) => setSectorFilter(e.target.value)}
                    className="appearance-none bg-transparent border border-outline-variant pl-4 pr-10 py-2 rounded font-label-md text-label-md text-on-surface focus:border-primary focus:ring-1 focus:ring-primary outline-none cursor-pointer"
                  >
                    <option>All Sectors</option>
                    <option>Public Safety</option>
                    <option>Healthcare</option>
                    <option>Civilian Operator</option>
                  </select>
                  <span className="material-symbols-outlined absolute right-3 top-1/2 -translate-y-1/2 text-outline pointer-events-none text-[20px]">arrow_drop_down</span>
                </div>

                {/* Risk Level Filter */}
                <div className="relative">
                  <select
                    value={riskFilter}
                    onChange={(e) => setRiskFilter(e.target.value)}
                    className="appearance-none bg-transparent border border-outline-variant pl-4 pr-10 py-2 rounded font-label-md text-label-md text-on-surface focus:border-primary focus:ring-1 focus:ring-primary outline-none cursor-pointer"
                  >
                    <option>All Risk Levels</option>
                    <option>Low Risk</option>
                    <option>Moderate</option>
                    <option>Red Flag</option>
                  </select>
                  <span className="material-symbols-outlined absolute right-3 top-1/2 -translate-y-1/2 text-outline pointer-events-none text-[20px]">arrow_drop_down</span>
                </div>

              </div>

              {/* Actions */}
              <div className="flex items-center gap-2 w-full lg:w-auto justify-end">
                <button className="flex items-center gap-2 px-4 py-2 border border-outline-variant rounded font-label-md text-label-md text-on-surface hover:bg-surface-container-high transition-colors">
                  <span className="material-symbols-outlined text-[18px]">download</span>
                  Export CSV
                </button>
              </div>
            </section>

            {/* Data Table Module */}
            <section className="bg-surface-container-lowest border border-outline-variant rounded flex flex-col flex-1 overflow-hidden shadow-sm">
              <div className="bg-surface-container border-b border-outline-variant px-4 py-3 flex items-center justify-between">
                <h2 className="font-headline-md text-headline-md text-primary font-bold">Registered Operators</h2>
                <span className="font-label-sm text-label-sm text-on-surface-variant font-mono">{filteredList.length} Records Found</span>
              </div>

              <div className="overflow-x-auto flex-1">
                <table className="w-full text-left border-collapse">
                  <thead className="bg-surface font-label-sm text-label-sm text-on-surface-variant uppercase tracking-wider sticky top-0 z-10 shadow-[0_1px_0_0_#c5c6ca]">
                    <tr>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Operator ID</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Name & Clearance</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Agency / Sector</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Status</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap">Last Active</th>
                      <th className="py-3 px-4 font-semibold whitespace-nowrap text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="font-body-md text-body-md text-on-surface">
                    {filteredList.map((row) => {
                      const isRedFlag = row.statusType === 'redflag';
                      const isPending = row.statusType === 'pending';

                      return (
                        <tr
                          key={row.id}
                          className={`border-b border-outline-variant transition-colors group relative ${
                            isRedFlag ? 'bg-[#FFF8F8] hover:bg-[#FFEBEE]' : 'hover:bg-surface-container-low'
                          }`}
                        >
                          {/* Indicator stripe */}
                          <td className={`absolute left-0 top-0 bottom-0 w-1 ${
                            isRedFlag ? 'bg-secondary' : isPending ? 'bg-amber-400' : 'bg-emerald-500'
                          }`}></td>

                          <td className={`py-4 px-4 font-mono font-bold whitespace-nowrap ${isRedFlag ? 'text-secondary' : 'text-primary'}`}>
                            {row.id}
                          </td>

                          <td className="py-4 px-4 min-w-[200px]">
                            <div className="flex items-center gap-3">
                              <div className={`w-8 h-8 rounded-full flex items-center justify-center border font-bold text-xs ${
                                isRedFlag
                                  ? 'bg-secondary/10 border-secondary text-secondary'
                                  : 'bg-surface-variant border-outline text-primary'
                              }`}>
                                {row.initials || row.name?.substring(0, 2).toUpperCase() || 'OP'}
                              </div>
                              <div>
                                <div className={`font-semibold ${isRedFlag ? 'text-secondary' : 'text-primary'}`}>
                                  {row.name}
                                </div>
                                <div className="text-xs text-on-surface-variant">{row.clearance}</div>
                              </div>
                            </div>
                          </td>

                          <td className="py-4 px-4">
                            <div className="font-medium">{row.agency}</div>
                            <div className="text-xs text-on-surface-variant">{row.sector}</div>
                          </td>

                          <td className="py-4 px-4">
                            {row.statusType === 'verified' && (
                              <span className="inline-flex items-center gap-1.5 px-2 py-0.5 bg-[#E8F5E9] text-[#1B5E20] border border-[#A5D6A7] rounded text-xs font-bold">
                                <span className="material-symbols-outlined text-[14px]">verified_user</span>
                                {row.status}
                              </span>
                            )}
                            {row.statusType === 'redflag' && (
                              <span className="inline-flex items-center gap-1.5 px-2 py-0.5 bg-secondary text-white rounded text-xs font-bold">
                                <span className="material-symbols-outlined text-[14px]">warning</span>
                                {row.status}
                              </span>
                            )}
                            {row.statusType === 'pending' && (
                              <span className="inline-flex items-center gap-1.5 px-2 py-0.5 bg-[#FFF8E1] text-[#F57F17] border border-[#FFE082] rounded text-xs font-bold">
                                <span className="material-symbols-outlined text-[14px]">pending_actions</span>
                                {row.status}
                              </span>
                            )}
                          </td>

                          <td className="py-4 px-4 whitespace-nowrap">
                            <div className="font-mono text-xs text-primary">{row.lastActive}</div>
                            <div className="text-xs text-on-surface-variant">{row.lastActiveSub}</div>
                          </td>

                          <td className="py-4 px-4 text-right whitespace-nowrap">
                            <div className="flex items-center justify-end gap-2">
                              {isRedFlag ? (
                                <>
                                  <button className="px-3 py-1 bg-surface text-on-surface border border-outline-variant hover:bg-surface-container rounded text-xs font-semibold">
                                    REVIEW
                                  </button>
                                  <button className="px-3 py-1 bg-secondary text-white border border-[#93000a] hover:bg-secondary-container rounded text-xs font-semibold">
                                    SUSPEND
                                  </button>
                                </>
                              ) : isPending ? (
                                <button className="px-3 py-1 bg-primary text-white hover:bg-surface-container-highest hover:text-primary rounded text-xs font-semibold">
                                  VERIFY ID
                                </button>
                              ) : (
                                <button className="px-3 py-1 text-primary border border-outline-variant hover:bg-surface-container rounded text-xs font-semibold">
                                  PROFILE
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              <div className="border-t border-outline-variant bg-surface px-4 py-3 flex items-center justify-between">
                <span className="font-label-sm text-label-sm text-on-surface-variant">Showing 1 to {filteredList.length} of 1,248 entries</span>
                <div className="flex items-center gap-1">
                  <button className="p-1 text-outline hover:text-primary disabled:opacity-50" disabled>
                    <span className="material-symbols-outlined text-[20px]">chevron_left</span>
                  </button>
                  <button className="w-7 h-7 flex items-center justify-center font-bold text-xs bg-primary text-white rounded">1</button>
                  <button className="w-7 h-7 flex items-center justify-center text-xs text-on-surface hover:bg-surface-container rounded">2</button>
                  <button className="w-7 h-7 flex items-center justify-center text-xs text-on-surface hover:bg-surface-container rounded">3</button>
                  <span className="text-outline text-xs px-1">...</span>
                  <button className="p-1 text-on-surface hover:text-primary">
                    <span className="material-symbols-outlined text-[20px]">chevron_right</span>
                  </button>
                </div>
              </div>
            </section>

          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
