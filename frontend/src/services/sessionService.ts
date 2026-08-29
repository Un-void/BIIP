import api from './api';
import { Session } from '@/types';

export const sessionService = {
  create: async (station: string, lane?: string): Promise<Session> => {
    const res = await api.post('/sessions/', { station, lane });
    return res.data;
  },

  list: async (status?: string): Promise<{ total: number; sessions: Session[] }> => {
    const params = status ? { status } : {};
    const res = await api.get('/sessions/', { params });
    return res.data;
  },

  get: async (id: number): Promise<Session> => {
    const res = await api.get(`/sessions/${id}`);
    return res.data;
  },

  close: async (id: number, decision: string, notes?: string): Promise<Session> => {
    const res = await api.post(`/sessions/${id}/close`, { officer_decision: decision, officer_notes: notes });
    return res.data;
  }
};
