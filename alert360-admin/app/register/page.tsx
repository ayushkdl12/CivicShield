'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { createUserWithEmailAndPassword, updateProfile } from 'firebase/auth';
import { auth, db } from '@/lib/firebase';
import { doc, setDoc } from 'firebase/firestore';
import { useAuthStore } from '@/lib/store';
import { AlertCircle } from 'lucide-react';

export default function RegisterPage() {
  const router = useRouter();
  const setUser = useAuthStore((state) => state.setUser);

  const [role, setRole] = useState<'admin' | 'operator'>('operator');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [badgeId, setBadgeId] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (!auth) throw new Error('Firebase auth is not configured.');
      const result = await createUserWithEmailAndPassword(auth, email, password);
      await updateProfile(result.user, { displayName: name });

      // Save user record to Firestore if available
      if (db) {
        try {
          await setDoc(doc(db, 'users', result.user.uid), {
            name,
            email,
            role,
            badgeId,
            createdAt: new Date(),
            status: 'ACTIVE'
          });
        } catch (dbErr) {
          console.log('Firestore user write fallback:', dbErr);
        }
      }

      setUser({
        uid: result.user.uid,
        email: result.user.email || '',
        displayName: name,
      });

      router.push('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-surface hardware-grid px-4 relative overflow-hidden py-10">
      <div className="absolute inset-0 scanline z-0"></div>

      <div className="w-full max-w-[480px] z-10 relative">
        <div className="bg-surface-container-lowest border-2 border-outline-variant rounded p-8 shadow-sm">
          
          {/* Header */}
          <div className="text-center mb-6 border-b-2 border-primary pb-5">
            <div className="w-16 h-16 bg-primary text-on-primary rounded mx-auto mb-3 flex items-center justify-center">
              <span className="material-symbols-outlined text-4xl" style={{ fontVariationSettings: "'FILL' 1" }}>
                how_to_reg
              </span>
            </div>
            <h1 className="font-headline-lg text-headline-lg font-black text-primary tracking-tight">ALERT 360</h1>
            <p className="font-label-md text-label-md text-on-surface-variant uppercase tracking-widest mt-1">
              Create Account
            </p>
          </div>

          {/* Role Selection Tabs */}
          <div className="grid grid-cols-2 gap-2 mb-6 bg-surface-container-high p-1 rounded border border-outline-variant">
            <button
              type="button"
              onClick={() => setRole('operator')}
              className={`py-2 px-3 font-label-md text-label-md uppercase font-bold transition-all rounded ${
                role === 'operator'
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-on-surface-variant hover:text-primary'
              }`}
            >
              Field Operator
            </button>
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
          </div>

          {error && (
            <div className="mb-6 p-4 bg-[#ba1a1a]/10 border border-secondary rounded flex items-start space-x-3">
              <AlertCircle className="text-secondary flex-shrink-0" size={20} />
              <p className="font-label-sm text-label-sm text-secondary uppercase font-bold">{error}</p>
            </div>
          )}

          <form onSubmit={handleRegister} className="space-y-4">
            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-1">
                Full Name / Officer Title
              </label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary outline-none"
                placeholder={role === 'admin' ? 'Commander Alex Vance' : 'Officer Sarah Jenkins'}
                required
              />
            </div>

            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-1">
                Badge / Unit ID Number
              </label>
              <input
                type="text"
                value={badgeId}
                onChange={(e) => setBadgeId(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary outline-none"
                placeholder="CG-9042"
                required
              />
            </div>

            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-1">
                Official Email
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary outline-none"
                placeholder="name@civicguard.gov"
                required
              />
            </div>

            <div>
              <label className="block font-label-md text-label-md text-primary uppercase mb-1">
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface border border-outline-variant rounded font-body-md text-body-md text-primary focus:border-primary outline-none tracking-widest"
                placeholder="••••••••"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-secondary text-on-secondary font-label-md text-label-md py-3.5 px-4 rounded border-b-4 border-[#93000a] active:border-b-0 active:translate-y-1 transition-all flex items-center justify-center gap-2 hover:bg-secondary-container mt-6 disabled:opacity-50"
            >
              <span className="material-symbols-outlined text-lg">verified_user</span>
              {loading ? 'CREATING ACCOUNT...' : `REGISTER AS ${role.toUpperCase()}`}
            </button>
          </form>

          <div className="mt-6 pt-5 border-t border-outline-variant flex justify-between items-center text-xs">
            <span className="font-label-sm text-label-sm text-on-surface-variant uppercase">Already registered?</span>
            <Link
              href="/login"
              className="font-label-sm text-label-sm text-secondary font-bold uppercase hover:underline flex items-center gap-1"
            >
              <span>Back to Login</span>
              <span className="material-symbols-outlined text-sm">arrow_forward</span>
            </Link>
          </div>

        </div>
      </div>
    </div>
  );
}
