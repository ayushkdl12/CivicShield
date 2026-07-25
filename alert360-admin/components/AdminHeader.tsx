'use client';

import React from 'react';
import Link from 'next/link';

export default function AdminHeader({ title = 'Overview' }: { title?: string }) {
  return (
    <header className="bg-surface dark:bg-primary-container text-primary dark:text-primary-fixed font-headline-md text-headline-md w-full h-16 border-b border-outline-variant dark:border-outline flex items-center justify-between px-margin-desktop z-40 sticky top-0 shrink-0">
      <div className="font-headline-md text-headline-md font-bold text-primary dark:text-primary-fixed tracking-tight flex items-center gap-4">
        <Link href="/dashboard" className="hover:text-secondary transition-colors flex items-center gap-2">
          <span className="material-symbols-outlined text-secondary text-xl">shield</span>
          <span>ALERT 360</span>
        </Link>
        <span className="text-outline text-sm font-normal">/</span>
        <span className="text-on-surface-variant font-label-md text-label-md uppercase tracking-wider">{title}</span>
      </div>
      <div className="flex items-center gap-3 text-on-surface-variant text-xs font-mono">
        <div className="flex items-center gap-2 bg-surface-container-high px-3 py-1.5 rounded border border-outline-variant">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span className="font-semibold text-primary">SYSTEM ONLINE</span>
        </div>
      </div>
    </header>
  );
}
