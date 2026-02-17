import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // If 401 and not already retrying
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          
          const { access_token, refresh_token } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          
          // Retry original request
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed - logout
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }
    
    return Promise.reject(error);
  }
);

// API methods
export const authAPI = {
  login: (email, password) => api.post('/auth/login', { email, password }),
  register: (userData) => api.post('/auth/register', userData),
  logout: () => api.post('/auth/logout'),
  me: () => api.get('/auth/me'),
  refresh: (refreshToken) => api.post('/auth/refresh', { refresh_token: refreshToken }),
};

export const lettersAPI = {
  create: (data) => api.post('/letters/', data),
  getInbox: (page = 1, perPage = 20) => api.get(`/letters/inbox?page=${page}&per_page=${perPage}`),
  getSent: (page = 1, perPage = 20) => api.get(`/letters/sent?page=${page}&per_page=${perPage}`),
  getById: (id) => api.get(`/letters/${id}`),
  update: (id, data) => api.put(`/letters/${id}`, data),
  submit: (id) => api.post(`/letters/${id}/submit`),
  reply: (id, data) => api.post(`/letters/${id}/reply`, data),
  delete: (id) => api.delete(`/letters/${id}`),
};

export const usersAPI = {
  getMe: () => api.get('/users/me'),
  updateMe: (data) => api.put('/users/me', data),
  updatePreferences: (preferences) => api.put('/users/me/preferences', preferences),
  getPublicProfile: (id) => api.get(`/users/${id}/public`),
};

export const organizationsAPI = {
  list: (page = 1, perPage = 20, type = null) => {
    let url = `/organizations/?page=${page}&per_page=${perPage}`;
    if (type) url += `&type_filter=${type}`;
    return api.get(url);
  },
  getById: (id) => api.get(`/organizations/${id}`),
  create: (data) => api.post('/organizations/', data),
  update: (id, data) => api.put(`/organizations/${id}`, data),
};

export const matchesAPI = {
  list: (page = 1, perPage = 20) => api.get(`/matches/?page=${page}&per_page=${perPage}`),
  getById: (id) => api.get(`/matches/${id}`),
  getParticipants: (id) => api.get(`/matches/${id}/participants`),
  create: (data) => api.post('/matches/', data),
  updateStatus: (id, status, reason) => api.put(`/matches/${id}/status`, { status, reason }),
};

export const campaignsAPI = {
  list: (page = 1, activeOnly = false) => api.get(`/campaigns/?page=${page}&active_only=${activeOnly}`),
  getActive: () => api.get('/campaigns/active'),
  getFeatured: () => api.get('/campaigns/featured'),
  getById: (id) => api.get(`/campaigns/${id}`),
  getBySlug: (slug) => api.get(`/campaigns/slug/${slug}`),
};

export const moderationAPI = {
  getQueue: (page = 1, contentType = null) => {
    let url = `/moderation/queue?page=${page}`;
    if (contentType) url += `&content_type=${contentType}`;
    return api.get(url);
  },
  getLetter: (id) => api.get(`/moderation/letter/${id}`),
  moderateLetter: (id, action, notes) => api.post(`/moderation/letter/${id}`, { action, notes }),
  moderateVoiceNote: (id, action, notes) => api.post(`/moderation/voice-note/${id}`, { action, notes }),
  moderateMedia: (id, action, notes) => api.post(`/moderation/media/${id}`, { action, notes }),
  getStats: () => api.get('/moderation/stats'),
};

export default api;
