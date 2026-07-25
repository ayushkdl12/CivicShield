'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { signInWithEmailAndPassword } from 'firebase/auth';
import { auth } from '@/lib/firebase';
import { useAuthStore } from '@/lib/store';
import { AlertCircle } from 'lucide-react';

export default function LoginPage() {
  const router = useRouter();
  const setUser = useAuthStore((state) => state.setUser);
  const [role, setRole] = useState<'admin' | 'operator'>('admin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (!auth) {
        // Firebase not configured — use offline/dev mode login
        setUser({
          uid: 'dev-admin-001',
          email: email || 'admin@civicguard.dev',
          displayName: role === 'admin' ? 'System Administrator' : 'Field Operator',
        });
        router.push('/dashboard');
        return;
      }
      const result = await signInWithEmailAndPassword(auth, email, password);
      setUser({
        uid: result.user.uid,
        email: result.user.email || '',
        displayName: result.user.displayName || (role === 'admin' ? 'System Administrator' : 'Field Operator'),
      });
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Invalid credentials. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-surface hardware-grid px-4 relative overflow-hidden">
      <div className="absolute inset-0 scanline z-0"></div>

      <div className="w-full max-w-[448px] z-10 relative">
        <div className="bg-surface-container-lowest border-2 border-outline-variant rounded p-8 shadow-sm">
          
          {/* Header */}
          <div className="text-center mb-6 border-b-2 border-primary pb-5">
            <div className="w-16 h-16 bg-primary text-on-primary rounded mx-auto mb-3 flex items-center justify-center">
              <span className="material-symbols-outlined text-4xl" style={{ fontVariationSettings: "'FILL' 1" }}>
                {role === 'admin' ? 'admin_panel_settings' : 'badge'}
              </span>
            </div>
            <h1 className="font-headline-lg text-headline-lg font-black text-primary tracking-tight">ALERT 360</h1>
            <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-widest mt-1">
              {role === 'admin' ? 'Administrator Login' : 'Operator Login'}
            </p>
          </div>

          {/* Role Selection Tabs */}
          <div className="grid grid-cols-2 gap-2 mb-6 bg-surface-container-high p-1 rounded border border-outline-variant">
            <button
              type="button"
              onClick={() => setRole('admin')}
              className={`py-2 px-3 font-label-md text-label-md uppercase font-bold transition-all rounded ${
                role === 'admin'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-on-surface-variant hover:text-primary'
              }`}
            >
              Administrator
            </button>
            <button
              type="button"
              onClick={() => setRole('operator')}
              className={`py-2 px-3 font-label-md text-label-md uppercase font-bold transition-all rounded ${
                role === 'operator'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-on-surface-variant hover:text-primary'
              }`}
            >
              Operator
            </button>
          </div>

          {error && (
            <div className="mb-6 p-4 bg-[#ba1a1a]/10 border border-secondary rounded flex items-start space-x-3">
              <AlertCircle className="text-secondary flex-shrink-0" size={20} />
              <p className="font-label-sm text-label-sm text-secondary uppercase font-bold">{error}</p>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-2">
                {role === 'admin' ? 'Admin Email' : 'Operator Email'}
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-3 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all"
                placeholder={role === 'admin' ? 'admin@civicguard.gov' : 'operator.04@civicguard.gov'}
                required
              />
            </div>

            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-2">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-4 py-3 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary focus:ring-1 focus:ring-primary outline-none transition-all tracking-widest"
                placeholder="••••••••"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-secondary text-on-secondary font-label-md text-label-md py-3.5 px-4 rounded border-b-4 border-[#93000a] active:border-b-0 active:translate-y-1 transition-all flex items-center justify-center gap-2 hover:bg-secondary-container mt-6 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span className="material-symbols-outlined text-lg">login</span>
              {loading ? 'AUTHENTICATING...' : `LOGIN AS ${role.toUpperCase()}`}
            </button>
          </form>

          <div className="mt-6 pt-5 border-t border-outline-variant flex justify-between items-center text-xs">
            <span className="font-label-sm text-label-sm text-on-surface-variant uppercase">Need an account?</span>
            <Link
              href="/register"
              className="font-label-sm text-label-sm text-secondary font-bold uppercase hover:underline flex items-center gap-1"
            >
              <span>Register Account</span>
              <span className="material-symbols-outlined text-sm">arrow_forward</span>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
