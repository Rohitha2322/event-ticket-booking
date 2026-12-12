const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const TOKEN_KEY = 'token'

export const tokenStorage = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

function readErrorMessage(body) {
  if (typeof body?.detail === 'string') return body.detail
  if (Array.isArray(body?.detail)) return body.detail.map((error) => error.msg).join(', ')
  return 'Something went wrong. Please try again.'
}

async function request(path, { method = 'GET', body, params } = {}) {
  const url = new URL(`${API_URL}${path}`)
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) url.searchParams.set(key, value)
  })

  const headers = { 'Content-Type': 'application/json' }
  const token = tokenStorage.get()
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(url, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })
  if (response.status === 204) return null

  const data = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(readErrorMessage(data), response.status)
  return data
}

// One place that knows every backend URL.
export const api = {
  register: (data) => request('/api/auth/register', { method: 'POST', body: data }),
  login: (data) => request('/api/auth/login', { method: 'POST', body: data }),
  listEvents: () => request('/api/events'),
  searchEvents: (filters) => request('/api/events/search', { params: filters }),
  createEvent: (data) => request('/api/events', { method: 'POST', body: data }),
  updateEvent: (id, data) => request(`/api/events/${id}`, { method: 'PUT', body: data }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: 'DELETE' }),
  addSeats: (id, seats) => request(`/api/events/${id}/add-seats`, { method: 'POST', body: { seats } }),
  bookTickets: (id, tickets) => request(`/api/events/${id}/book`, { method: 'POST', body: { tickets } }),
  myBookings: () => request('/api/bookings/me'),
  cancelBooking: (id) => request(`/api/bookings/${id}/cancel`, { method: 'POST' }),
}