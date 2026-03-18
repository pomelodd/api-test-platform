import axios from 'axios'

const http = axios.create({ baseURL: '/api' })

http.interceptors.response.use(
  (r) => r.data,
  (err) => Promise.reject(err.response?.data?.error || err.message || 'Request failed')
)

export const capturesApi = {
  list: (params) => http.get('/captures', { params }),
  import: (data) => http.post('/captures/import', data),
  normalize: () => http.post('/captures/normalize'),
  clear: () => http.delete('/captures/clear'),
}

export const schemasApi = {
  list: () => http.get('/schemas'),
  analyze: (id) => http.post(`/schemas/${id}/analyze`),
  generateCases: (id) => http.post(`/schemas/${id}/generate-cases`),
  analyzeAll: () => http.post('/schemas/analyze-all'),
}

export const testCasesApi = {
  list: (params) => http.get('/test-cases', { params }),
  update: (id, data) => http.put(`/test-cases/${id}`, data),
  delete: (id) => http.delete(`/test-cases/${id}`),
  batchDelete: (ids) => http.post('/test-cases/batch-delete', { ids }),
}

export const testRunsApi = {
  list: () => http.get('/test-runs'),
  create: (data) => http.post('/test-runs', data),
  get: (id) => http.get(`/test-runs/${id}`),
  delete: (id) => http.delete(`/test-runs/${id}`),
}

export const dashboardApi = {
  stats: () => http.get('/dashboard/stats'),
}

export const settingsApi = {
  get: () => http.get('/settings'),
  save: (data) => http.post('/settings', data),
  testConnection: () => http.post('/settings/test-connection'),
}
