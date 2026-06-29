// ═══════════════════════════════════════════════════
//  api.js — Central API helper
//  Shared fetch wrapper used by dashboard.js and admin.js
// ═══════════════════════════════════════════════════

const API_BASE = 'http://localhost:8000/api';

/**
 * Authenticated fetch wrapper.
 * Automatically injects the Bearer token and handles
 * 401 responses by redirecting to login.
 */
async function apiFetch(path, options = {}) {
  const token = getToken();

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {})
    }
  });

  if (response.status === 401) {
    logout();
    return null;
  }

  return response;
}

/**
 * Shorthand helpers
 */
async function apiGet(path) {
  return apiFetch(path, { method: 'GET' });
}

async function apiPost(path, body) {
  return apiFetch(path, {
    method: 'POST',
    body:   body ? JSON.stringify(body) : undefined
  });
}

async function apiPatch(path, body) {
  return apiFetch(path, {
    method: 'PATCH',
    body:   body ? JSON.stringify(body) : undefined
  });
}

async function apiDelete(path) {
  return apiFetch(path, { method: 'DELETE' });
}