import axios from 'axios'

const api = axios.create({
  baseURL: '',
})

export async function fetchDashboard() {
  const { data } = await api.get('/api/dashboard')
  return data
}

export async function fetchNews(params?: Record<string, unknown>) {
  const { data } = await api.get('/api/news', { params })
  return data
}

export async function fetchArticle(id: string | number) {
  const { data } = await api.get(`/api/news/${id}`)
  return data
}

export async function submitArticle(payload: Record<string, unknown>) {
  const { data } = await api.post('/api/news', payload)
  return data
}

export async function fetchCompanies() {
  const { data } = await api.get('/api/companies')
  return data
}

export async function addToWatchlist(companyId: string | number) {
  const { data } = await api.post(`/api/watchlist/${companyId}`)
  return data
}

export async function removeFromWatchlist(companyId: string | number) {
  const { data } = await api.delete(`/api/watchlist/${companyId}`)
  return data
}

export async function fetchAlerts() {
  const { data } = await api.get('/api/alerts')
  return data
}

export async function markAlertRead(id: string | number) {
  const { data } = await api.patch(`/api/alerts/${id}`, { is_read: true })
  return data
}

export async function markAlertUnread(id: string | number) {
  const { data } = await api.patch(`/api/alerts/${id}`, { is_read: false })
  return data
}

export async function fetchSettings() {
  const { data } = await api.get('/api/settings')
  return data
}

export async function updateSettings(key: string, value: string) {
  const { data } = await api.patch('/api/settings', { key, value })
  return data
}

export default api
