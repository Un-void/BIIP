import api from './api';
import { ScreeningResult } from '@/types';

export const screeningService = {
  run: async (sessionId: number): Promise<ScreeningResult> => {
    const res = await api.post(`/screening/${sessionId}/run`);
    return res.data;
  },

  getResult: async (sessionId: number): Promise<ScreeningResult> => {
    const res = await api.get(`/screening/${sessionId}/result`);
    return res.data;
  }
};
