import axios from 'axios';

const api = axios.create({
  baseURL: ((import.meta as any).env && (import.meta as any).env.VITE_API_URL) || '/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('medvision_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      if (!window.location.pathname.includes('/login') && !window.location.pathname.includes('/register')) {
        localStorage.removeItem('medvision_token');
        localStorage.removeItem('medvision_user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
