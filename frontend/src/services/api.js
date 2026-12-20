import axios from 'axios';
import { approveExternalRequest } from './groqConsent';

const getApiBaseUrl = () => {
  if (import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL;
  }
  return '/api';
};

const API_BASE_URL = getApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token to all outgoing requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('codechat_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Auto-handle 401 Unauthorized
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 428 && !error.config.headers['X-RepoLens-External']
        && approveExternalRequest(error.response.data.detail,
          /^\/repos\/([^/]+)\/(?:generate-readme|explain-symbol)$/.exec(error.config.url)?.[1],
          error.config.headers.Authorization?.replace(/^Bearer /, ''))) {
      error.config.headers['X-RepoLens-External'] = 'allow';
      return api.request(error.config);
    }
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('codechat_token');
      localStorage.removeItem('codechat_user');
      if (window.location.pathname !== '/login' && window.location.pathname !== '/signup') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
