'use client';

import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthState } from 'react-firebase-hooks/auth';
import { auth } from '@/lib/firebase';
import { useAuthStore } from '@/lib/store';

export default function ProtectedRoute({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const [user, loading] = useAuthState(auth);
  const storeUser = useAuthStore((state) => state.user);
  const setUser = useAuthStore((state) => state.setUser);

  useEffect(() => {
    if (!loading) {
      if (user) {
        if (
          !storeUser ||
          storeUser.uid !== user.uid ||
          storeUser.email !== user.email ||
          storeUser.displayName !== (user.displayName || '')
        ) {
          setUser({
            uid: user.uid,
            email: user.email || '',
            displayName: user.displayName || '',
          });
        }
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
