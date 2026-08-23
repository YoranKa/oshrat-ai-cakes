// API client — the single place that knows the backend address. No secrets here.
// Railway assigns each service an independent random suffix, so the backend host
// cannot be derived from the frontend host — the pairs are mapped explicitly.
const RAILWAY_BACKENDS = {
  'frontend-production-ec89.up.railway.app': 'https://backend-production-f4a0.up.railway.app',
  'frontend-staging-5b8d.up.railway.app': 'https://backend-staging-b995.up.railway.app',
};

const API_BASE = (() => {
  const host = window.location.hostname;
  if (host === 'localhost' || host === '127.0.0.1') return 'http://localhost:5000';
  if (window.OSHRAT_API_BASE) return window.OSHRAT_API_BASE;
  // An unknown host falls back to same-origin, which fails visibly on the first
  // request rather than silently talking to somebody else's backend.
  return RAILWAY_BACKENDS[host] || '';
})();

async function apiRequest(path, { method = 'GET', body, token } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const json = await response.json().catch(() => ({ success: false, error: 'Invalid server response' }));
  if (!response.ok || !json.success) {
    throw new Error(json.error || `Request failed (${response.status})`);
  }
  return json.data;
}

const api = {
  chat: (sessionId, message) =>
    apiRequest('/api/chat', { method: 'POST', body: { session_id: sessionId, message } }),

  generateImage: (orderId) =>
    apiRequest('/api/designs/generate', { method: 'POST', body: { order_id: orderId } }),

  listVersions: (orderId) => apiRequest(`/api/designs/${orderId}/versions`),

  restoreVersion: (orderId, versionId) =>
    apiRequest(`/api/designs/${orderId}/versions/${versionId}/restore`, { method: 'POST' }),

  calculatePrice: (orderId, versionId) =>
    apiRequest('/api/pricing/calculate', { method: 'POST', body: { order_id: orderId, version_id: versionId } }),

  submitOrder: (payload) => apiRequest('/api/orders', { method: 'POST', body: payload }),

  getGallery: () => apiRequest('/api/gallery'),

  adminLogin: (username, password) =>
    apiRequest('/api/admin/login', { method: 'POST', body: { username, password } }),

  adminOrders: (token, status) =>
    apiRequest(`/api/admin/orders${status ? `?status=${status}` : ''}`, { token }),

  adminOrderDetails: (token, orderId) => apiRequest(`/api/admin/orders/${orderId}`, { token }),

  adminApprove: (token, orderId) =>
    apiRequest(`/api/admin/orders/${orderId}/approve`, { method: 'POST', token }),

  adminReject: (token, orderId, note) =>
    apiRequest(`/api/admin/orders/${orderId}/reject`, { method: 'POST', token, body: { admin_note: note } }),
};

function getSessionId() {
  let id = localStorage.getItem('oshrat_session_id');
  if (!id) {
    id = `s-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem('oshrat_session_id', id);
  }
  return id;
}

function resetSession() {
  localStorage.removeItem('oshrat_session_id');
  localStorage.removeItem('oshrat_order_id');
  localStorage.removeItem('oshrat_selected_version');
}
