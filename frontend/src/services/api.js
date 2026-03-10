import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/api/auth/refresh`, null, {
            params: { refresh_token: refreshToken },
          });
          const { access_token, refresh_token } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        } catch (refreshError) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/auth';
        }
      }
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (username, password) =>
    api.post('/api/auth/login', new URLSearchParams({ username, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),
  register: (email, username, password) =>
    api.post('/api/auth/register', { email, username, password }),
  getMe: () => api.get('/api/auth/me'),
  logout: () => api.post('/api/auth/logout'),
};

// Weather API
export const weatherAPI = {
  getCurrentWeather: (city) => api.get(`/api/weather/current?city=${city}`),
  getForecast: (city, days = 10) => api.get(`/api/weather/forecast?city=${city}&days=${days}`),
  getRecommendations: (city) => api.get(`/api/weather/recommendations?city=${city}`),
  getAirQuality: (city) => api.get(`/api/weather/air-quality?city=${city}`),
  getAlerts: () => api.get('/api/weather/alerts'),
  checkAlerts: (city) => api.post(`/api/weather/alerts/check?city=${city}`),
};

// User API
export const userAPI = {
  getProfile: () => api.get('/api/user/profile'),
  updateProfile: (data) => api.put('/api/user/profile', data),
  getSearchHistory: (limit = 10) => api.get(`/api/user/search-history?limit=${limit}`),
  clearSearchHistory: () => api.delete('/api/user/search-history'),
  deleteSearchHistory: (id) => api.delete(`/api/user/search-history/${id}`),
};

// Favorites API
export const favoritesAPI = {
  getFavorites: () => api.get('/api/favorites'),
  addFavorite: (city, country) => api.post('/api/favorites', { city, country }),
  removeFavorite: (city) => api.delete(`/api/favorites/${city}`),
  getFavoriteWeather: (city) => api.get(`/api/favorites/weather/${city}`),
};

// AI Chat API (Grok)
export const aiAPI = {
  chat: (message, weatherContext, recommendations, conversationHistory) =>
    api.post('/api/ai/chat', {
      message,
      weather_context: weatherContext,
      recommendations,
      conversation_history: conversationHistory,
    }),
  getWeatherInsights: (weatherData, forecastData) =>
    api.post('/api/ai/insights', {
      weather_data: weatherData,
      forecast_data: forecastData,
    }),
  getStatus: () => api.get('/api/ai/status'),
};

export default api;

