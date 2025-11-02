/**
 * API Service
 * Centralized API communication following service layer pattern
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Configure axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

/**
 * Generate SQL query from natural language
 * @param {Object} request - Query request object
 * @returns {Promise} API response
 */
export const generateSQL = async (request) => {
  try {
    const response = await api.post('/generate-sql', request);
    return response.data;
  } catch (error) {
    if (error.response) {
      throw new Error(error.response.data?.error_message || 'Failed to generate SQL');
    }
    throw new Error('Network error. Please check your connection.');
  }
};

/**
 * Check API health
 * @returns {Promise} Health status
 */
export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    throw new Error('API health check failed');
  }
};

export default api;
