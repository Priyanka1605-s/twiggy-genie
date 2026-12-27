import axios from 'axios'

export const API_URL = (
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
).replace(/\/$/, '')

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('twiggy_token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

export const authAPI = {
  signup: (name: string, email: string, password: string) =>
    api.post('/api/auth/signup', { name, email, password }),

  login: (email: string, password: string) =>
    api.post('/api/auth/login', { email, password }),

  me: () => api.get('/api/auth/me'),

  updateProfile: (data: Record<string, unknown>) =>
    api.patch('/api/auth/profile', data),
}

export const restaurantAPI = {
  search: (params: Record<string, unknown> = {}) =>
    api.get('/api/restaurants/search', { params }),

  menu: (id: string) =>
    api.get(`/api/restaurants/${id}/menu`),
}

export const cartAPI = {
  view: () => api.get('/api/cart'),

  add: (dish_id: string, quantity = 1) =>
    api.post('/api/cart/add', { dish_id, quantity }),

  update: (dish_id: string, quantity: number) =>
    api.patch('/api/cart/update', { dish_id, quantity }),

  clear: () => api.delete('/api/cart/clear'),
}

export const orderAPI = {
  list: () => api.get('/api/orders'),

  preview: () => api.post('/api/orders/preview'),

  track: (id: string) =>
    api.get(`/api/orders/${id}/track`),

  cancel: (id: string) =>
    api.post(`/api/orders/${id}/cancel`),
}

export const chatAPI = {
  send: (message: string) =>
    api.post('/api/chat', { message }),

  reset: () => api.post('/api/chat/reset'),
}
