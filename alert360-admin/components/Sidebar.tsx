'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuthStore } from '@/lib/store';
import { auth } from '@/lib/firebase';
import { signOut } from 'firebase/auth';
import { useRouter } from 'next/navigation';

const menuItems = [
  { href: '/dashboard', label: 'Overview', icon: 'dashboard' },
  { href: '/live-feed', label: 'CCTV Live AI', icon: 'videocam' },
  { href: '/dispatch', label: 'Dispatch Center', icon: 'emergency' },
  { href: '/incidents', label: 'Incident Reports', icon: 'report_problem' },
  { href: '/users', label: 'User Database', icon: 'group' },
  { href: '/logs', label: 'System Logs', icon: 'receipt_long' },
  { href: '/settings', label: 'Settings', icon: 'settings_applications' },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();

  const handleLogout = async () => {
    if (auth) {
      await signOut(auth);
    }
    useAuthStore.getState().setUser(null);
    router.push('/login');
  };

  return (
    <nav className="glass-panel text-slate-100 font-label-md fixed left-0 top-0 h-full w-64 border-r border-slate-800/80 flex flex-col z-50 shadow-2xl">
      {/* Brand Header */}
      <div className="p-6 border-b border-slate-800/80">
        <Link href="/dashboard" className="flex items-center gap-3.5 mb-5 cursor-pointer group">
          <div className="w-10 h-10 bg-red-600/90 text-white rounded-lg flex items-center justify-center shadow-lg shadow-red-600/30 group-hover:scale-105 transition-all duration-200">
            <span className="material-symbols-outlined text-2xl" style={{ fontVariationSettings: "'FILL' 1" }}>shield</span>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-headline-md text-headline-md font-black text-white tracking-wider">ALERT 360</h1>
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            </div>
            <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-widest">Tactical Command</p>
          </div>
        </Link>

        {/* Emergency Dispatch Button */}
        <Link href="/dispatch" className="w-full bg-gradient-to-r from-red-600 to-red-700 text-white font-bold text-xs uppercase tracking-wider py-3 px-4 rounded-md border border-red-500/50 shadow-lg shadow-red-900/40 hover:from-red-500 hover:to-red-600 active:scale-98 transition-all flex items-center justify-center gap-2">
          <span className="material-symbols-outlined text-lg">add_alert</span>
          DISPATCH UNIT
        </Link>
      </div>

      {/* System Status Pill */}
      <div className="px-6 py-3 border-b border-slate-800/50 bg-slate-900/50 flex items-center justify-between text-xs">
        <span className="text-slate-400 font-medium">NETWORK STATUS</span>
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span> ONLINE
        </span>
      </div>

      {/* Main Navigation */}
      <div className="flex-1 py-4 overflow-y-auto space-y-1">
        <ul className="space-y-1 px-3">
          {menuItems.map((item) => {
            const isActive = pathname === item.href || (pathname === '/' && item.href === '/dashboard');

            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`transition-all duration-200 flex items-center gap-3.5 px-4 py-2.5 rounded-md text-sm font-semibold ${
                    isActive
                      ? 'bg-red-500/15 text-red-400 border border-red-500/30 shadow-md shadow-red-950/20'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                  }`}
                >
                  <span className={`material-symbols-outlined text-xl ${isActive ? 'text-red-400' : 'text-slate-400'}`}>
                    {item.icon}
                  </span>
                  <span>{item.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>

      {/* Footer Controls */}
      <div className="border-t border-slate-800/80 p-3 bg-slate-950/40">
        <button
          onClick={handleLogout}
          className="w-full text-left text-slate-400 hover:text-red-400 hover:bg-red-500/10 transition-all flex items-center gap-3 px-4 py-2.5 rounded-md text-sm font-medium"
        >
          <span className="material-symbols-outlined text-xl">logout</span>
          <span>Sign Out</span>
        </button>
      </div>
    </nav>
  );
}
