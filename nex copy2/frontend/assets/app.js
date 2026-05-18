const API_BASE = window.location.origin;

const dayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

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

async function apiGet(path, params) {
  const url = new URL(API_BASE + path);
  Object.entries(params || {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && String(v).length > 0) url.searchParams.set(k, v);
  });
  const resp = await fetch(url.toString());
  if (!resp.ok) throw new Error(await resp.text());
  return resp.json();
}

function renderList(container, items, renderItem) {
  container.innerHTML = '';
  if (!items || items.length === 0) {
    container.appendChild(el('div', { class: 'small', text: 'No results.' }));
    return;
  }
  items.forEach((it) => container.appendChild(renderItem(it)));
}

async function loadRoutesIntoSelect() {
  const routes = await apiGet('/public/routes');
  const select = document.getElementById('routeSelect');
  select.innerHTML = '';

  select.appendChild(el('option', { value: '', text: 'All routes' }));
  routes.forEach((r) => {
    select.appendChild(el('option', { value: r.id, text: `${r.name} (${r.origin} → ${r.destination})` }));
  });
}

async function loadSchedules() {
  const routeId = document.getElementById('routeSelect').value;
  const schedules = await apiGet('/public/schedules', routeId ? { routeId } : {});
  const tbody = document.getElementById('scheduleRows');
  tbody.innerHTML = '';

  for (const s of schedules) {
    const tr = document.createElement('tr');

    const driverText = s.Driver ? `${s.Driver.fullName} (${s.Driver.phone})` : '';
    const busText = s.Bus ? `${s.Bus.code} (${s.Bus.plateNumber})` : '';

    const predBtn = el('button', { type: 'button', text: 'Predict' });
    const predCell = document.createElement('td');
    predCell.appendChild(predBtn);

    predBtn.addEventListener('click', async () => {
      predBtn.disabled = true;
      predBtn.textContent = '...';
      try {
        const pred = await apiGet('/public/predictions/arrival', { scheduleId: s.id });
        predBtn.textContent = pred.mode === 'ml' ? 'ML' : 'Baseline';
        predCell.appendChild(el('div', { class: 'small', text: `Arrive: ${pred.predictedArrivalTime}` }));
      } catch (e) {
        predBtn.textContent = 'Predict';
        alert(String(e));
      } finally {
        predBtn.disabled = false;
      }
    });

    tr.appendChild(el('td', { text: dayNames[Number(s.dayOfWeek)] ?? String(s.dayOfWeek) }));
    tr.appendChild(el('td', { text: s.departureTime }));
    tr.appendChild(el('td', { text: s.arrivalTime }));
    tr.appendChild(el('td', { text: busText }));
    tr.appendChild(el('td', { text: driverText }));
    tr.appendChild(predCell);

    tbody.appendChild(tr);
  }
}

async function doSearch() {
  const q = document.getElementById('q').value.trim();
  if (!q) return;

  const meta = document.getElementById('searchMeta');
  meta.textContent = 'Searching...';

  const results = await apiGet('/public/search', { q });
  meta.textContent = `Mode: ${results.mode}`;

  const routesEl = document.getElementById('routes');
  const extrasEl = document.getElementById('extras');

  renderList(routesEl, results.routes, (r) =>
    el('div', { class: 'card' }, [
      el('div', { text: r.name }),
      el('div', { class: 'small', text: `${r.origin} → ${r.destination}` })
    ])
  );

  const combined = [];
  (results.buses || []).forEach((b) => combined.push({ type: 'bus', value: b }));
  (results.drivers || []).forEach((d) => combined.push({ type: 'driver', value: d }));

  renderList(extrasEl, combined, (it) => {
    if (it.type === 'bus') {
      const b = it.value;
      return el('div', { class: 'card' }, [
        el('div', { text: `Bus: ${b.code}` }),
        el('div', { class: 'small', text: `Plate: ${b.plateNumber} • Capacity: ${b.capacity}` })
      ]);
    }

    const d = it.value;
    return el('div', { class: 'card' }, [
      el('div', { text: `Driver: ${d.fullName}` }),
      el('div', { class: 'small', text: `Phone: ${d.phone}` })
    ]);
  });
}

async function main() {
  document.getElementById('searchBtn').addEventListener('click', doSearch);
  document.getElementById('q').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') doSearch();
  });

  await loadRoutesIntoSelect();
  await loadSchedules();

  document.getElementById('routeSelect').addEventListener('change', loadSchedules);
}

main().catch((e) => alert(String(e)));
