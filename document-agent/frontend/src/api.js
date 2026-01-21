import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  
  // Don't set Content-Type for FormData (axios will handle it)
  if (config.data instanceof FormData) {
    delete config.headers['Content-Type'];
  }
  
  return config;
});

// Auth API
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  }),
  getMe: () => api.get('/auth/me'),
};

// Documents API
export const documentsAPI = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/documents/upload', formData);
  },
  list: () => api.get('/documents/'),
  get: (id) => api.get(`/documents/${id}`),
  delete: (id) => api.delete(`/documents/${id}`),
  summarize: (documentId) => api.post('/documents/summarize', { document_id: documentId }),
  compare: (docId1, docId2) => api.post('/documents/compare', {
    document_id_1: docId1,
    document_id_2: docId2,
  }),
  askQuestion: (documentId, question) => api.post('/documents/question', {
    document_id: documentId,
    question,
  }),
  generateReport: (documentIds, reportType = 'executive') => api.post('/documents/generate-report', {
    document_ids: documentIds,
    report_type: reportType,
  }),
};

export default api;
