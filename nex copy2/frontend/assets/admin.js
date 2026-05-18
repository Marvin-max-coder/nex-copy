const API_BASE = 'http://localhost:4000';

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

function logout() {
  setToken(null);
  window.location.href = 'login.html';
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

async function apiFormData(path, formData) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const resp = await fetch(API_BASE + path, {
    method: 'POST',
    headers,
    body: formData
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

function getDayName(dayOfWeek) {
  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const shortDays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  
  // If it's a string (like 'Mon'), convert to full name
  if (typeof dayOfWeek === 'string') {
    const idx = shortDays.indexOf(dayOfWeek);
    return idx >= 0 ? days[idx] : dayOfWeek;
  }
  
  // If it's a number, use it as index
  return days[Number(dayOfWeek)] || String(dayOfWeek);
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
    columns.forEach((c) => {
      const td = el('td', { text: String(it[c.key] ?? '') });
      tr.appendChild(td);
    });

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
    const buses = await api('/admin/buses');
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
        await api('/admin/buses', { method: 'POST', body: payload });
        await loadTab('buses');
      },
      async (id, payload) => {
        await api(`/admin/buses/${id}`, { method: 'PUT', body: payload });
        await loadTab('buses');
      },
      async (id) => {
        await api(`/admin/buses/${id}`, { method: 'DELETE' });
        await loadTab('buses');
      }
    );
    const elTab = document.getElementById('tab-buses');
    elTab.innerHTML = '';
    elTab.appendChild(node);
  }

  if (tab === 'drivers') {
    const drivers = await api('/admin/drivers');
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
        await api(`/admin/drivers/${id}`, { method: 'PUT', body: payload });
        await loadTab('drivers');
      },
      async (id) => {
        await api(`/admin/drivers/${id}`, { method: 'DELETE' });
        await loadTab('drivers');
      }
    );

    const elTab = document.getElementById('tab-drivers');
    elTab.innerHTML = '';
    elTab.appendChild(node);
  }

  if (tab === 'routes') {
    const routes = await api('/admin/routes');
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
    const schedules = await api('/admin/schedules');

    const wrap = el('div');
    wrap.appendChild(el('h3', { text: 'Schedules' }));
    wrap.appendChild(el('div', { class: 'small', text: 'Create schedules using routeId/busId/driverId from the other tabs.' }));

    const form = el('div', { class: 'card' });
    const fields = {
      routeId: el('input', { placeholder: 'routeId' }),
      busId: el('input', { placeholder: 'busId' }),
      driverId: el('input', { placeholder: 'driverId' }),
      dayOfWeek: el('input', { placeholder: 'dayOfWeek (Sun, Mon, Tue, Wed, Thu, Fri, Sat)' }),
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
        dayOfWeek: fields.dayOfWeek.value,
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
      ['id', 'routeId', 'busId', 'driverId', 'dayOfWeek', 'departureTime', 'arrivalTime', 'effectiveFrom'].forEach((k) => {
        let displayText = String(s[k] ?? '');
        if (k === 'dayOfWeek') {
          displayText = getDayName(s[k]);
        }
        tr.appendChild(el('td', { text: displayText }));
      });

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
  ['buses', 'drivers', 'routes', 'schedules', 'crawler'].forEach((t) => {
    show(document.getElementById(`tab-${t}`), t === tab);
  });
  if (tab !== 'crawler') {
    loadTab(tab).catch((e) => setMsg('adminMsg', String(e)));
  }
}



function onAuthed() {
  const token = getToken();
  
  // If no token, redirect to login
  if (!token) {
    window.location.href = 'login.html';
    return;
  }

  // User is authenticated, show admin card and logout button
  show(document.getElementById('adminCard'), true);
  show(document.getElementById('logoutBtn'), true);
  selectTab('buses');
}

async function main() {
  // Check authentication first
  const token = getToken();
  if (!token) {
    window.location.href = 'login.html';
    return;
  }

  // Logout button
  document.getElementById('logoutBtn').addEventListener('click', logout);

  // Tab buttons
  document.querySelectorAll('[data-tab]').forEach((b) => {
    b.addEventListener('click', () => selectTab(b.getAttribute('data-tab')));
  });

  // Crawler form handlers
  document.getElementById('crawlImageBtn').addEventListener('click', async () => {
    const fileInput = document.getElementById('crawlImage');
    if (!fileInput.files.length) {
      setMsg('adminMsg', 'Please select an image file');
      return;
    }

    const resultsDiv = document.getElementById('crawlResults');
    setMsg('adminMsg', 'Scanning image...');
    resultsDiv.style.display = 'none';

    try {
      const formData = new FormData();
      formData.append('image', fileInput.files[0]);

      const r = await apiFormData('/admin/crawl/run', formData);
      resultsDiv.innerHTML = `
        <strong>Scan Complete!</strong><br/>
        Created: ${r.results.created} | Updated: ${r.results.updated}<br/>
        Rows processed: ${r.rowsProcessed}<br/>
        ${r.results.errors.length > 0 ? `Errors: ${r.results.errors.join(', ')}<br/>` : ''}
      `;
      resultsDiv.style.display = 'block';
      setMsg('adminMsg', 'Image scanned successfully!');
      fileInput.value = '';
    } catch (e) {
      setMsg('adminMsg', `Error: ${String(e)}`);
    }
  });

  document.getElementById('crawlUrlBtn').addEventListener('click', async () => {
    const urlInput = document.getElementById('crawlUrl');
    const url = urlInput.value.trim();
    if (!url) {
      setMsg('adminMsg', 'Please enter a URL');
      return;
    }

    const resultsDiv = document.getElementById('crawlResults');
    setMsg('adminMsg', 'Scraping URL...');
    resultsDiv.style.display = 'none';

    try {
      const r = await api('/admin/crawl/run', { method: 'POST', body: { url } });
      resultsDiv.innerHTML = `
        <strong>Scrape Complete!</strong><br/>
        Created: ${r.results.created} | Updated: ${r.results.updated}<br/>
        Rows processed: ${r.rowsProcessed}<br/>
        ${r.results.errors.length > 0 ? `Errors: ${r.results.errors.join(', ')}<br/>` : ''}
      `;
      resultsDiv.style.display = 'block';
      setMsg('adminMsg', 'URL scraped successfully!');
      urlInput.value = '';
    } catch (e) {
      setMsg('adminMsg', `Error: ${String(e)}`);
    }
  });

  onAuthed();
}

main().catch((e) => alert(`Fatal error: ${String(e)}`));

