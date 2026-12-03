import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const requestUrl = error.config?.url || '';
    const isAuthRequest = requestUrl.includes('/auth/login') || requestUrl.includes('/auth/register');
    if (error.response && error.response.status === 401 && !isAuthRequest) {
      localStorage.removeItem('token');
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const auth = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
};

export const documents = {
  uploadDocuments: (files, onProgress) => {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    return api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onProgress,
    });
  },
  getDocuments: () => api.get('/documents'),
  deleteDocument: (id) => api.delete(`/documents/${id}`),
};

export const chat = {
  sendQuery: (question, conversationId) => api.post('/chat/query', { question, conversation_id: conversationId }),
  getChatHistory: () => api.get('/chat/history'),
  getConversation: (id) => api.get(`/chat/${id}`),
  deleteConversation: (id) => api.delete(`/chat/${id}`),
};

export const quiz = {
  getAll: () => api.get('/quiz'),
  getByDocumentId: (documentId) => api.get(`/quiz/${documentId}`),
  generate: (documentId, numQuestions, difficulty, topic) => 
    api.post('/quiz/generate', { document_id: documentId, num_questions: numQuestions, difficulty, topic }),
};

export default api;
