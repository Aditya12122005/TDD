import axios from 'axios'

export const api = axios.create({
  // In Vite development, use the same-origin proxy. Deployments can set an absolute API URL.
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 10_000,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('event_booking_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export function getErrorMessage(error) {
  const detail = error?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item) => item.msg).join(', ')
  if (!error?.response && (error?.code === 'ECONNABORTED' || error?.code === 'ERR_NETWORK')) {
    return 'The event service is unavailable. Start the backend and try again.'
  }
  return error?.message || 'Something went wrong. Please try again.'
}
