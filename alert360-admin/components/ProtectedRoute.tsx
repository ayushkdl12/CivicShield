'use client';

import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { auth } from '@/lib/firebase';
import { useAuthStore } from '@/lib/store';

// Conditionally import react-firebase-hooks only when auth is available
let useAuthState: any = null;
if (auth) {
  try {
    useAuthState = require('react-firebase-hooks/auth').useAuthState;
  } catch {}
}

export default function ProtectedRoute({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const storeUser = useAuthStore((state) => state.user);
  const setUser = useAuthStore((state) => state.setUser);

  // If Firebase is not configured, bypass auth and run in offline/dev mode
  if (!auth || !useAuthState) {
    return <>{children}</>;
  }

  return <ProtectedRouteWithAuth router={router} storeUser={storeUser} setUser={setUser}>{children}</ProtectedRouteWithAuth>;
}

function ProtectedRouteWithAuth({
  children,
  router,
  storeUser,
  setUser,
}: {
  children: React.ReactNode;
  router: any;
  storeUser: any;
  setUser: any;
}) {
  const [user, loading] = useAuthState(auth);

  useEffect(() => {
    if (!loading) {
      if (user) {
        setUser({
          uid: user.uid,
          email: user.email || '',
          displayName: user.displayName || '',
        });
      } else if (!storeUser) {
        router.replace('/login');
      }
    }
  }, [user, storeUser, loading, router, setUser]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-surface">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (!user && !storeUser) {
    return null;
  }

  return <>{children}</>;
}

