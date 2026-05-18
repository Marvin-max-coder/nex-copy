const API_BASE = window.location.origin;

function setMsg(id, msg) {
  const el = document.getElementById(id);
  if (el) el.textContent = msg || '';
}

async function login() {
  setMsg('loginMsg', 'Logging in...');
  const username = document.getElementById('username').value;
  const password = document.getElementById('password').value;
  try {
    const resp = await fetch(`${API_BASE}/api/v1/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    if (!resp.ok) {
      const err = await resp.text();
      setMsg('loginMsg', err);
      return;
    }
    const data = await resp.json();
    // Store token
    if (data.token) {
      localStorage.setItem('tms_token', data.token);
    }
    // Redirect to admin dashboard
    window.location.href = 'admin.html';
  } catch (e) {
    setMsg('loginMsg', String(e));
  }
}

document.getElementById('loginBtn').addEventListener('click', login);
