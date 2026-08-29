import api from './api';

export const biometricService = {
  capture: async (sessionId: number, file: Blob) => {
    const formData = new FormData();
    formData.append('session_id', sessionId.toString());
    formData.append('file', file, 'capture.jpg');

    const res = await api.post('/biometrics/capture', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },

  verify: async (sessionId: number) => {
    const res = await api.post(`/biometrics/verify/${sessionId}`);
    return res.data;
  }
};
