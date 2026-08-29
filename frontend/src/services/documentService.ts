import api from './api';
import { Document } from '@/types';

export const documentService = {
  upload: async (sessionId: number, docType: string, file: File) => {
    const formData = new FormData();
    formData.append('session_id', sessionId.toString());
    formData.append('doc_type', docType);
    formData.append('file', file);

    const res = await api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },

  process: async (docId: number) => {
    const res = await api.post(`/documents/${docId}/process`);
    return res.data;
  },

  listBySession: async (sessionId: number): Promise<Document[]> => {
    const res = await api.get(`/documents/session/${sessionId}`);
    return res.data;
  }
};
