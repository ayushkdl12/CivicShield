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
    await signOut(auth);
    useAuthStore.getState().setUser(null);
    router.push('/login');
  };

  return (
    <nav className="bg-surface-container-lowest dark:bg-primary-container text-primary dark:text-primary-fixed font-label-md text-label-md fixed left-0 top-0 h-full w-64 border-r border-outline-variant dark:border-outline flat no shadows flex flex-col z-50">
      {/* Header */}
      <div className="p-6 border-b border-outline-variant">
        <Link href="/dashboard" className="flex items-center gap-4 mb-4 cursor-pointer group">
          <div className="w-10 h-10 bg-primary text-on-primary rounded flex items-center justify-center group-hover:scale-105 transition-transform">
            <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>shield</span>
          </div>
          <div>
            <h1 className="font-headline-md text-headline-md font-black text-primary dark:text-primary-fixed tracking-tight group-hover:text-secondary transition-colors">ALERT 360</h1>
            <p className="font-label-sm text-label-sm text-on-surface-variant uppercase">Admin Portal</p>
          </div>
        </Link>
        {/* CTA */}
        <Link href="/dispatch" className="w-full bg-secondary text-on-secondary font-label-md text-label-md py-3 px-4 rounded border-b-4 border-[#93000a] active:border-b-0 active:translate-y-1 transition-all flex items-center justify-center gap-2 hover:bg-secondary-container">
          <span className="material-symbols-outlined text-lg">add_alert</span>
          NEW INCIDENT
        </Link>
      </div>

      {/* Main Tabs */}
      <div className="flex-1 py-4 overflow-y-auto">
        <ul className="space-y-1">
          {menuItems.map((item) => {
            const isActive = pathname === item.href || (pathname === '/' && item.href === '/dashboard');

            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`transition-all flex items-center gap-3 px-6 py-3 active:scale-95 duration-75 ${
                    isActive
                      ? 'bg-primary dark:bg-primary-fixed text-on-primary dark:text-on-primary-fixed font-bold border-l-4 border-secondary'
                      : 'text-on-surface-variant dark:text-on-primary-container hover:bg-surface-container-high dark:hover:bg-on-primary-fixed-variant'
                  }`}
                >
                  <span className="material-symbols-outlined">{item.icon}</span>
                  <span>{item.label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </div>

      {/* Footer Tabs */}
      <div className="border-t border-outline-variant p-4">
        <ul className="space-y-1">
          <li>
            <Link
              href="/support"
              className="text-on-surface-variant dark:text-on-primary-container hover:bg-surface-container-high dark:hover:bg-on-primary-fixed-variant transition-all flex items-center gap-3 px-6 py-3 active:scale-95 duration-75"
            >
              <span className="material-symbols-outlined">help</span>
              <span>Support</span>
            </Link>
          </li>
          <li>
            <button
              onClick={handleLogout}
              className="w-full text-left text-on-surface-variant dark:text-on-primary-container hover:bg-surface-container-high dark:hover:bg-on-primary-fixed-variant transition-all flex items-center gap-3 px-6 py-3 active:scale-95 duration-75"
            >
              <span className="material-symbols-outlined">logout</span>
              <span>Log Out</span>
            </button>
          </li>
        </ul>
      </div>
    </nav>
  );
}
