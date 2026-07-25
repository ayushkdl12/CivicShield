import { create } from 'zustand';

interface User {
  uid: string;
  email: string;
  displayName?: string;
  role?: string;
}

interface AuthStore {
  user: User | null;
  loading: boolean;
  setUser: (user: User | null) => void;
  setLoading: (loading: boolean) => void;
}

export const useAuthStore = create<AuthStore>((set) => ({
  user: null,
  loading: true,
  setUser: (user) => set({ user }),
  setLoading: (loading) => set({ loading }),
}));

interface Alert {
  id: string;
  userId: string;
  type: 'sos' | 'incident' | 'system';
  status: 'active' | 'resolved' | 'acknowledged';
  timestamp: number;
  location?: { lat: number; lng: number };
  description?: string;
}

interface DashboardStore {
  alerts: Alert[];
  setAlerts: (alerts: Alert[]) => void;
  addAlert: (alert: Alert) => void;
}

export const useDashboardStore = create<DashboardStore>((set) => ({
  alerts: [],
  setAlerts: (alerts) => set({ alerts }),
  addAlert: (alert) => set((state) => ({ alerts: [alert, ...state.alerts] })),
}));
