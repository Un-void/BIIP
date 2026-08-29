import api from './api';

export const authService = {
  login: async (badge_number: string, password: string) => {
    const response = await api.post('/auth/login', { badge_number, password });
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('officer', JSON.stringify(response.data));
    }
    return response.data;
  },
  
  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('officer');
  },

  getCurrentOfficer: () => {
    const data = localStorage.getItem('officer');
    return data ? JSON.parse(data) : null;
  }
};
