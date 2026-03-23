import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_URL = `${BACKEND_URL}/api`;

const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 responses
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      window.location.href = "/auth";
    }
    return Promise.reject(error);
  }
);

// Auth
export const authAPI = {
  register: (data) => api.post("/auth/register", data),
  login: (data) => api.post("/auth/login", data),
  getMe: () => api.get("/auth/me"),
};

// Code Generation
export const codeAPI = {
  generate: (data) => api.post("/generate-code", data),
};

// Debug
export const debugAPI = {
  analyze: (data) => api.post("/debug-error", data),
};

// Conversations
export const conversationAPI = {
  create: (data) => api.post("/conversations", data),
  sendMessage: (id, data) => api.post(`/conversations/${id}/messages`, data),
  list: (params) => api.get("/conversations", { params }),
  get: (id) => api.get(`/conversations/${id}`),
  delete: (id) => api.delete(`/conversations/${id}`),
};

// History
export const historyAPI = {
  getAll: (params) => api.get("/history", { params }),
  getItem: (id) => api.get(`/history/${id}`),
  deleteItem: (id) => api.delete(`/history/${id}`),
  clearAll: () => api.delete("/history"),
};

// Settings
export const settingsAPI = {
  get: () => api.get("/settings"),
  update: (data) => api.put("/settings", data),
};

export default api;
