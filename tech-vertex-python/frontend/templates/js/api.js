// api.js — thin wrapper around the Tech Vertex REST API
const API_BASE = '/api';

async function apiRequest(method, path, body, auth = false) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const token = localStorage.getItem('tv_admin_token');
    if (token) headers['Authorization'] = `Bearer ${token}`;
  }
  const res = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  let data = null;
  try { data = await res.json(); } catch { /* no body */ }
  if (!res.ok) {
    const err = new Error((data && data.error) || 'Request failed.');
    err.status = res.status;
    throw err;
  }
  return data;
}

const api = {
  get: (path, auth) => apiRequest('GET', path, null, auth),
  post: (path, body, auth) => apiRequest('POST', path, body, auth),
  put: (path, body, auth) => apiRequest('PUT', path, body, auth),
  del: (path, auth) => apiRequest('DELETE', path, null, auth),
};
