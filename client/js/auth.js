// ═══════════════════════════════════════════════════
//  CFMS — auth.js
//  Handles: Login, Registration, Session Management
// ═══════════════════════════════════════════════════


// ════════════════════════════════════════════════════
//  SESSION MANAGEMENT
// ════════════════════════════════════════════════════
function saveSession(token, user) {
  localStorage.setItem('cfms_token', token);
  localStorage.setItem('cfms_user',  JSON.stringify(user));
}

function isLoggedIn() {
  return !!localStorage.getItem('cfms_token');
}

function getToken() {
  return localStorage.getItem('cfms_token');
}

function getUser() {
  const user = localStorage.getItem('cfms_user');
  return user ? JSON.parse(user) : null;
}

function logout(reason = '') {
  localStorage.removeItem('cfms_token');
  localStorage.removeItem('cfms_user');
  const url = reason
    ? `login.html?reason=${encodeURIComponent(reason)}`
    : 'login.html';
  window.location.replace(url);
}
(function checkLoginReason() {
  const params = new URLSearchParams(window.location.search);
  const reason = params.get('reason');
  if (reason) {
    // Wait for DOM to be ready
    document.addEventListener('DOMContentLoaded', () => {
      showAlert(reason, 'error');
    });
  }
})();
// ── Auth Guard ────────────────────────────────────────
(function authGuard() {
  const path        = window.location.pathname;
  const isProtected = path.includes('dashboard.html') || path.includes('admin.html');
  const isLoginPage = path.includes('login.html') || path.endsWith('/pages/') || path.endsWith('/');

  if (isProtected && !isLoggedIn()) {
    window.location.replace('login.html');
  } else if (isLoginPage && isLoggedIn()) {
    window.location.replace('dashboard.html');
  }
})();

// ════════════════════════════════════════════════════
//  TAB SWITCHING
// ════════════════════════════════════════════════════
function switchTab(tab) {
  const loginForm    = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');
  if (!loginForm || !registerForm) return;

  const isLogin = tab === 'login';
  const tabs    = document.querySelectorAll('.tab');
  tabs[0].classList.toggle('active', isLogin);
  tabs[1].classList.toggle('active', !isLogin);
  loginForm.classList.toggle('active', isLogin);
  registerForm.classList.toggle('active', !isLogin);
  hideAlert();
  clearErrors();
}

// ════════════════════════════════════════════════════
//  PASSWORD VISIBILITY
// ════════════════════════════════════════════════════
function togglePass(inputId, btn) {
  const input   = document.getElementById(inputId);
  const isPass  = input.type === 'password';
  input.type        = isPass ? 'text' : 'password';
  btn.textContent   = isPass ? '🙈' : '👁';
  btn.setAttribute('aria-label',   isPass ? 'Hide password' : 'Show password');
  btn.setAttribute('aria-pressed', isPass ? 'true' : 'false');
}

// ════════════════════════════════════════════════════
//  ALERTS & VALIDATION
// ════════════════════════════════════════════════════
function showAlert(message, type = 'error') {
  const el = document.getElementById('alert');
  if (!el) return;
  el.textContent = (type === 'error' ? '⚠ ' : '✓ ') + message;
  el.className   = `alert ${type} show`;
}

function hideAlert() {
  const el = document.getElementById('alert');
  if (el) el.className = 'alert';
}

function showFieldError(errorId, show) {
  const errorEl = document.getElementById(errorId);
  const inputEl = document.getElementById(errorId.replace('Err', ''));
  if (errorEl) errorEl.classList.toggle('show', show);
  if (inputEl) inputEl.classList.toggle('error-input', show);
  return show;
}

function clearErrors() {
  document.querySelectorAll('.field-error').forEach(el => el.classList.remove('show'));
  document.querySelectorAll('input').forEach(el => el.classList.remove('error-input'));
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

// ════════════════════════════════════════════════════
//  LOADING STATE
// ════════════════════════════════════════════════════
function setLoading(buttonId, isLoading) {
  const btn = document.getElementById(buttonId);
  if (!btn) return;
  btn.disabled = isLoading;
  btn.classList.toggle('loading', isLoading);
}

// ════════════════════════════════════════════════════
//  LOGIN
// ════════════════════════════════════════════════════
const loginForm = document.getElementById('loginForm');
if (loginForm) {
  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearErrors();
    hideAlert();

    const email    = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPass').value;

    let isValid = true;
    if (!isValidEmail(email)) isValid = !showFieldError('loginEmailErr', true);
    if (!password)            isValid = !showFieldError('loginPassErr', true);
    if (!isValid) return;

    setLoading('loginBtn', true);

    try {
      const response = await fetch(`${API_BASE}/auth/login`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ email, password })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed. Please try again.');
      }

      saveSession(data.access_token, data.user);
      showAlert('Login successful! Redirecting...', 'success');
      setTimeout(() => window.location.replace('dashboard.html'), 1000);

    } catch (error) {
      if (error.name === 'TypeError') {
        showAlert('Cannot connect to server. Make sure the backend is running.');
      } else {
        showAlert(error.message);
      }
    } finally {
      setLoading('loginBtn', false);
    }
  });
}

// ════════════════════════════════════════════════════
//  REGISTER
// ════════════════════════════════════════════════════
const registerForm = document.getElementById('registerForm');
if (registerForm) {
  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearErrors();
    hideAlert();

    const name            = document.getElementById('regName').value.trim();
    const email           = document.getElementById('regEmail').value.trim();
    const password        = document.getElementById('regPass').value;
    const passwordConfirm = document.getElementById('regPassConfirm').value;

    let isValid = true;
    if (!name)                        isValid = !showFieldError('regNameErr', true);
    if (!isValidEmail(email))         isValid = !showFieldError('regEmailErr', true);
    if (password.length < 8)          isValid = !showFieldError('regPassErr', true);
    if (password !== passwordConfirm) isValid = !showFieldError('regPassConfirmErr', true);
    if (!isValid) return;

    setLoading('registerBtn', true);

    try {
      const response = await fetch(`${API_BASE}/auth/register`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ name, email, password })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Registration failed. Please try again.');
      }

      showAlert('Account created successfully! You can now log in.', 'success');
      setTimeout(() => switchTab('login'), 1500);

    } catch (error) {
      if (error.name === 'TypeError') {
        showAlert('Cannot connect to server. Make sure the backend is running.');
      } else {
        showAlert(error.message);
      }
    } finally {
      setLoading('registerBtn', false);
    }
  });
}

// ════════════════════════════════════════════════════
//  TOKEN EXPIRY HANDLING
// ════════════════════════════════════════════════════
function getTokenExpiry() {
  const token = getToken();
  if (!token) return null;
  try {
    // JWT payload is the middle part, base64 encoded
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.exp ? new Date(payload.exp * 1000) : null;
  } catch {
    return null;
  }
}

function isTokenExpired() {
  const expiry = getTokenExpiry();
  if (!expiry) return true;
  return Date.now() >= expiry.getTime();
}

// Check every minute — if expired, redirect to login with a message
function startTokenExpiryWatcher() {
  setInterval(() => {
    if (isTokenExpired()) {
      logout();
    }
  }, 60 * 1000); // check every 60 seconds
}

(function authGuard() {
  const path        = window.location.pathname;
  const isProtected = path.includes('dashboard.html') || path.includes('admin.html');
  const isLoginPage = path.includes('login.html') || path.endsWith('/pages/') || path.endsWith('/');

  if (isProtected && !isLoggedIn()) {
    window.location.replace('login.html');
  } else if (isLoginPage && isLoggedIn()) {
    window.location.replace('dashboard.html');
  } else if (isProtected) {
    startTokenExpiryWatcher(); // ← ADD THIS
  }
})();