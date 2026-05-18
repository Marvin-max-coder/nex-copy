const API_BASE = window.location.origin;

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => {
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, v);
  });
  (children || []).forEach((c) => node.appendChild(c));
  return node;
}

function getToken() {
  return localStorage.getItem('tms_token');
}

function setToken(t) {
  if (!t) localStorage.removeItem('tms_token');
  else localStorage.setItem('tms_token', t);
}

async function api(path, { method = 'GET', body } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const resp = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  });

  if (!resp.ok) throw new Error(await resp.text());
  return resp.json();
}

function show(elm, on) {
  elm.classList.toggle('hidden', !on);
}

function setMsg(id, msg) {
  document.getElementById(id).textContent = msg || '';
}

function renderTable(title, items, columns, onCreate, onUpdate, onDelete) {
  const wrap = el('div');
  wrap.appendChild(el('h3', { text: title }));

  const form = el('div', { class: 'card' });
  const inputs = {};

  columns.forEach((c) => {
    const inp = el('input', { placeholder: c.placeholder || c.key });
    inputs[c.key] = inp;
    form.appendChild(el('label', { text: c.label || c.key }));
    form.appendChild(inp);
  });

  const createBtn = el('button', { text: 'Create' });
  createBtn.addEventListener('click', async () => {
    const payload = {};
    columns.forEach((c) => {
      const v = inputs[c.key].value;
      payload[c.key] = c.cast ? c.cast(v) : v;
    });
    await onCreate(payload);
  });

  form.appendChild(el('div', { style: 'margin-top:10px' }, [createBtn]));
  wrap.appendChild(form);

  const table = el('table');
  const thead = el('thead');
  const trh = el('tr');
  columns.forEach((c) => trh.appendChild(el('th', { text: c.label || c.key })));
  trh.appendChild(el('th', { text: 'Actions' }));
  thead.appendChild(trh);
  table.appendChild(thead);

  const tbody = el('tbody');
  (items || []).forEach((it) => {
    const tr = el('tr');
    columns.forEach((c) => tr.appendChild(el('td', { text: String(it[c.key] ?? '') })));

    const actions = el('td');
    const delBtn = el('button', { text: 'Delete' });
    delBtn.addEventListener('click', async () => onDelete(it.id));

    const updBtn = el('button', { text: 'Update' });
    updBtn.addEventListener('click', async () => {
      const payload = {};
      columns.forEach((c) => {
        const v = prompt(`New ${c.key}:`, String(it[c.key] ?? ''));
        if (v !== null) payload[c.key] = c.cast ? c.cast(v) : v;
      });
      await onUpdate(it.id, payload);
    });

    actions.appendChild(updBtn);
    actions.appendChild(delBtn);
    tr.appendChild(actions);

    tbody.appendChild(tr);
  });

  table.appendChild(tbody);
  wrap.appendChild(table);
  return wrap;
}

async function loadTab(tab) {
  setMsg('adminMsg', 'Loading...');

  if (tab === 'buses') {
    const buses = await api('/api/v1/admin/buses');
    const node = renderTable(
      'Buses',
      buses,
      [
        { key: 'code', label: 'Code' },
        { key: 'plateNumber', label: 'Plate' },
        { key: 'capacity', label: 'Capacity', cast: (v) => Number(v) },
        { key: 'status', label: 'Status' }
      ],
      async (payload) => {
        await api('/api/v1/admin/buses', { method: 'POST', body: payload });
        await loadTab('buses');
      },
      async (id, payload) => {
        await api(`/api/v1/admin/buses/${id}`, { method: 'PUT', body: payload });
        await loadTab('buses');
      },
      async (id) => {
        await api(`/api/v1/admin/buses/${id}`, { method: 'DELETE' });
        await loadTab('buses');
      }
    );
    const elTab = document.getElementById('tab-buses');
    elTab.innerHTML = '';
    elTab.appendChild(node);
  }

  if (tab === 'drivers') {
    const drivers = await api('/api/v1/admin/drivers');
    const node = renderTable(
      'Drivers',
      drivers,
      [
        { key: 'fullName', label: 'Name' },
        { key: 'phone', label: 'Phone' },
        { key: 'licenseNumber', label: 'License' },
        { key: 'status', label: 'Status' }
      ],
      async (payload) => {
        await api('/admin/drivers', { method: 'POST', body: payload });
        await loadTab('drivers');
      },
      async (id, payload) => {
        await api(`/api/v1/admin/drivers/${id}`, { method: 'PUT', body: payload });
        await loadTab('drivers');
      },
      async (id) => {
        await api(`/api/v1/admin/drivers/${id}`, { method: 'DELETE' });
        await loadTab('drivers');
      }
    );

    const elTab = document.getElementById('tab-drivers');
    elTab.innerHTML = '';
    elTab.appendChild(node);
  }

  if (tab === 'routes') {
    const routes = await api('/api/v1/admin/routes');
    const node = renderTable(
      'Routes',
      routes,
      [
        { key: 'name', label: 'Name' },
        { key: 'origin', label: 'Origin' },
        { key: 'destination', label: 'Destination' },
        { key: 'distanceKm', label: 'Distance (km)', cast: (v) => (v === '' ? null : Number(v)) }
      ],
      async (payload) => {
        await api('/admin/routes', { method: 'POST', body: payload });
        await loadTab('routes');
      },
      async (id, payload) => {
        await api(`/admin/routes/${id}`, { method: 'PUT', body: payload });
        await loadTab('routes');
      },
      async (id) => {
        await api(`/admin/routes/${id}`, { method: 'DELETE' });
        await loadTab('routes');
      }
    );

    const elTab = document.getElementById('tab-routes');
    elTab.innerHTML = '';
    elTab.appendChild(node);
  }

  if (tab === 'schedules') {
    const schedules = await api('/api/v1/admin/schedules');

    const wrap = el('div');
    wrap.appendChild(el('h3', { text: 'Schedules' }));
    wrap.appendChild(el('div', { class: 'small', text: 'Create schedules using routeId/busId/driverId from the other tabs.' }));

    const form = el('div', { class: 'card' });
    const fields = {
      routeId: el('input', { placeholder: 'routeId' }),
      busId: el('input', { placeholder: 'busId' }),
      driverId: el('input', { placeholder: 'driverId' }),
      dayOfWeek: el('input', { placeholder: 'dayOfWeek (0-6)' }),
      departureTime: el('input', { placeholder: '08:00:00' }),
      arrivalTime: el('input', { placeholder: '08:25:00' }),
      effectiveFrom: el('input', { placeholder: '2026-01-01' }),
      effectiveTo: el('input', { placeholder: 'optional' })
    };

    Object.entries(fields).forEach(([k, inp]) => {
      form.appendChild(el('label', { text: k }));
      form.appendChild(inp);
    });

    const createBtn = el('button', { text: 'Create' });
    createBtn.addEventListener('click', async () => {
      const payload = {
        routeId: Number(fields.routeId.value),
        busId: Number(fields.busId.value),
        driverId: Number(fields.driverId.value),
        dayOfWeek: Number(fields.dayOfWeek.value),
        departureTime: fields.departureTime.value,
        arrivalTime: fields.arrivalTime.value,
        effectiveFrom: fields.effectiveFrom.value,
        effectiveTo: fields.effectiveTo.value || null
      };
      await api('/admin/schedules', { method: 'POST', body: payload });
      await loadTab('schedules');
    });

    form.appendChild(el('div', { style: 'margin-top:10px' }, [createBtn]));
    wrap.appendChild(form);

    const table = el('table');
    const thead = el('thead');
    thead.appendChild(
      el('tr', {}, [
        el('th', { text: 'id' }),
        el('th', { text: 'routeId' }),
        el('th', { text: 'busId' }),
        el('th', { text: 'driverId' }),
        el('th', { text: 'dayOfWeek' }),
        el('th', { text: 'depart' }),
        el('th', { text: 'arrive' }),
        el('th', { text: 'effectiveFrom' }),
        el('th', { text: 'Actions' })
      ])
    );
    table.appendChild(thead);

    const tbody = el('tbody');
    (schedules || []).forEach((s) => {
      const tr = el('tr');
      ['id', 'routeId', 'busId', 'driverId', 'dayOfWeek', 'departureTime', 'arrivalTime', 'effectiveFrom'].forEach((k) =>
        tr.appendChild(el('td', { text: String(s[k] ?? '') }))
      );

      const actions = el('td');
      const delBtn = el('button', { text: 'Delete' });
      delBtn.addEventListener('click', async () => {
        await api(`/admin/schedules/${s.id}`, { method: 'DELETE' });
        await loadTab('schedules');
      });
      actions.appendChild(delBtn);
      tr.appendChild(actions);
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);

    wrap.appendChild(table);

    const elTab = document.getElementById('tab-schedules');
    elTab.innerHTML = '';
    elTab.appendChild(wrap);
  }

  setMsg('adminMsg', '');
}

function selectTab(tab) {
  ['buses', 'drivers', 'routes', 'schedules'].forEach((t) => {
    show(document.getElementById(`tab-${t}`), t === tab);
  });
  loadTab(tab).catch((e) => setMsg('adminMsg', String(e)));
}

async function login() {
  setMsg('loginMsg', 'Logging in...');
  const username = document.getElementById('username').value;
  const password = document.getElementById('password').value;

  const resp = await fetch(API_BASE + '/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });

  if (!resp.ok) {
    setMsg('loginMsg', 'Login failed');
    throw new Error(await resp.text());
  }

  const data = await resp.json();
  if (data.role !== 'admin') throw new Error('Not an admin user');

  setToken(data.token);
  setMsg('loginMsg', '');
  onAuthed();
}

function logout() {
  setToken(null);
  onAuthed();
}

function onAuthed() {
  const token = getToken();
  show(document.getElementById('logoutBtn'), !!token);
  show(document.getElementById('adminCard'), !!token);
  show(document.getElementById('loginCard'), true);

  if (token) {
    selectTab('buses');
  } else {
    setMsg('adminMsg', '');
  }
}

async function main() {
  document.getElementById('loginBtn').addEventListener('click', () => login().catch((e) => setMsg('loginMsg', String(e))));
  document.getElementById('logoutBtn').addEventListener('click', logout);

  document.querySelectorAll('[data-tab]').forEach((b) => {
    b.addEventListener('click', () => selectTab(b.getAttribute('data-tab')));
  });

  document.getElementById('crawlBtn').addEventListener('click', async () => {
    setMsg('adminMsg', 'Running crawler...');
    try {
      const r = await api('/api/v1/admin/crawl/run', { method: 'POST' });
      setMsg('adminMsg', JSON.stringify(r));
    } catch (e) {
      setMsg('adminMsg', String(e));
    }
  });

  onAuthed();
}

main().catch((e) => alert(String(e)));
