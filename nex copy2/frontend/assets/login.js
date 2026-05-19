const API_BASE = 'http://localhost:4000';

function setMsg(msg, type = 'error') {
  const msgEl = document.getElementById('loginMsg');
  msgEl.textContent = msg;
  msgEl.className = type;
}

function setToken(t) {
  if (!t) localStorage.removeItem('tms_token');
  else localStorage.setItem('tms_token', t);
}

function getToken() {
  return localStorage.getItem('tms_token');
}

async function login() {
  const username = document.getElementById('username').value.trim();
  const password = document.getElementById('password').value;

  if (!username || !password) {
    setMsg('Please enter both username and password', 'error');
    return;
  }

  const loginBtn = document.getElementById('loginBtn');
  loginBtn.disabled = true;

  setMsg('Logging in...', 'info');

  try {
    const resp = await fetch(API_BASE + '/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });

    if (!resp.ok) {
      const errorText = await resp.text();
      try {
        const errorJson = JSON.parse(errorText);
        setMsg(`Login failed: ${errorJson.error || 'Invalid credentials'}`, 'error');
      } catch {
        setMsg('Login failed: Invalid credentials', 'error');
      }
      loginBtn.disabled = false;
      return;
    }

    const data = await resp.json();
    if (data.role !== 'admin') {
      setMsg('Access denied: Not an admin user', 'error');
      loginBtn.disabled = false;
      return;
    }

    setToken(data.token);
    setMsg('Login successful! Redirecting...', 'success');
    
    setTimeout(() => {
      window.location.href = 'admin.html';
    }, 800);
  } catch (e) {
    setMsg(`Connection error: ${String(e)}`, 'error');
    loginBtn.disabled = false;
  }
}

async function main() {
  // Check if already logged in
  const token = getToken();
  if (token) {
    window.location.href = 'admin.html';
    return;
  }

  const loginBtn = document.getElementById('loginBtn');
  const usernameInput = document.getElementById('username');
  const passwordInput = document.getElementById('password');

  // Login button click
  loginBtn.addEventListener('click', () => login());

  // Enter key in either field
  usernameInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') login();
  });
  
  passwordInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') login();
  });

  // Focus on username field
  usernameInput.focus();
}

main().catch((e) => alert(`Fatal error: ${String(e)}`));
