const API = '';

// --- SAYFA NAVİGASYON ---

function showPage(name) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('page-' + name).classList.add('active');

  const btn = document.querySelector(`.nav-btn[data-page="${name}"]`);
  if (btn) btn.classList.add('active');

  history.pushState(null, '', '/' + name);

  if (name === 'status') loadStatus();
  if (name === 'map') loadMap();
  if (name === 'devices') loadDevices();
  if (name === 'users') loadUsers();
  if (name === 'reports') initReportDates();
}

// --- ANLIK DURUM ---

async function loadStatus() {
  const data = await get('/api/devices/status');
  if (!data) return;

  const total = data.length;
  const charging = data.filter(d => d.status === 'CHARGING').length;
  const out = data.filter(d => d.status === 'OUT').length;

  document.getElementById('stat-total').textContent = total;
  document.getElementById('stat-charging').textContent = charging;
  document.getElementById('stat-out').textContent = out;

  const tbody = document.getElementById('status-tbody');
  tbody.innerHTML = data.map(d => `
    <tr>
      <td>${d.serial_number}</td>
      <td>${d.label || '—'}</td>
      <td>${badge(d.status)}</td>
      <td>${d.assigned_user || '—'}</td>
      <td>${d.checked_out_at ? formatDate(d.checked_out_at) : '—'}</td>
    </tr>
  `).join('');
}

// Her 5 saniyede bir otomatik yenile
setInterval(() => {
  if (document.getElementById('page-status').classList.contains('active')) {
    loadStatus();
  }
}, 5000);

// --- HARİTA ---

let deviceMap = null;
const deviceMarkers = {};
const STALE_THRESHOLD_MS = 30 * 60 * 1000; // 30 dakika

function ensureMapInitialized() {
  if (deviceMap) return;
  deviceMap = L.map('device-map').setView([41.015137, 28.979530], 6);
  // API anahtarı gerektirmez (CARTO karoları artık anahtar istiyor)
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıda bulunanları',
    maxZoom: 19,
  }).addTo(deviceMap);
}

async function loadMap() {
  ensureMapInitialized();

  const data = await get('/api/devices/locations/latest');
  if (!data) return;

  const seenDeviceIds = new Set();

  data.forEach(loc => {
    seenDeviceIds.add(loc.device_id);
    const isStale = (Date.now() - new Date(loc.recorded_at).getTime()) > STALE_THRESHOLD_MS;
    const label = loc.label || loc.serial_number;
    const popupText = `<b>${label}</b><br>${formatDate(loc.recorded_at)}${isStale ? ' (bayat)' : ''}`;

    if (deviceMarkers[loc.device_id]) {
      deviceMarkers[loc.device_id].setLatLng([loc.latitude, loc.longitude]);
      deviceMarkers[loc.device_id].setIcon(markerIcon(isStale));
      deviceMarkers[loc.device_id].getPopup().setContent(popupText);
    } else {
      const marker = L.marker([loc.latitude, loc.longitude], { icon: markerIcon(isStale) })
        .addTo(deviceMap)
        .bindPopup(popupText);
      deviceMarkers[loc.device_id] = marker;
    }
  });

  // Artık konum listesinde olmayan cihazların marker'ını kaldır
  Object.keys(deviceMarkers).forEach(id => {
    if (!seenDeviceIds.has(Number(id))) {
      deviceMap.removeLayer(deviceMarkers[id]);
      delete deviceMarkers[id];
    }
  });

  if (data.length > 0) {
    const bounds = data.map(loc => [loc.latitude, loc.longitude]);
    deviceMap.fitBounds(bounds, { padding: [30, 30], maxZoom: 15 });
  }
}

function markerIcon(isStale) {
  return L.divIcon({
    className: '',
    html: `<div class="map-marker ${isStale ? 'map-marker-stale' : 'map-marker-fresh'}"></div>`,
    iconSize: [16, 16],
  });
}

// --- CİHAZ YÖNETİMİ ---

async function loadDevices() {
  const data = await get('/api/admin/devices');
  if (!data) return;

  const showInactive = document.getElementById('dev-show-inactive').checked;
  const rows = showInactive ? data.filter(d => d.status === 'INACTIVE') : data.filter(d => d.status !== 'INACTIVE');

  const tbody = document.getElementById('devices-tbody');
  if (rows.length === 0) {
    const emptyText = showInactive ? 'Pasife alınan cihaz bulunmamaktadır.' : 'Aktif cihaz bulunmamaktadır.';
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:#aaa">${emptyText}</td></tr>`;
    return;
  }

  tbody.innerHTML = rows.map(d => `
    <tr class="${d.status === 'INACTIVE' ? 'row-inactive' : ''}">
      <td>${d.id}</td>
      <td>${d.serial_number}</td>
      <td>${d.label || '—'}</td>
      <td>${badge(d.status)}</td>
      <td>
        ${d.status !== 'INACTIVE'
          ? `<button class="btn-danger" onclick="deactivateDevice(${d.id})">Pasife Al</button>`
          : `<button class="btn-success" onclick="reactivateDevice(${d.id})">Aktife Al</button>`}
      </td>
    </tr>
  `).join('');
}

async function createDevice() {
  const serial = document.getElementById('dev-serial').value.trim();
  const label = document.getElementById('dev-label').value.trim();
  const msg = document.getElementById('dev-msg');

  if (!serial) { showMsg(msg, 'Seri numarası zorunlu.', false); return; }

  const res = await post('/api/admin/devices', { serial_number: serial, label: label || null });
  if (res) {
    showMsg(msg, `"${res.label || res.serial_number}" eklendi.`, true);
    document.getElementById('dev-serial').value = '';
    document.getElementById('dev-label').value = '';
    loadDevices();
  } else {
    showMsg(msg, 'Hata oluştu. Seri no zaten kayıtlı olabilir.', false);
  }
}

async function deactivateDevice(id) {
  if (!confirm('Bu cihazı pasife almak istediğinize emin misiniz?')) return;
  const res = await del(`/api/admin/devices/${id}`);
  if (res) loadDevices();
}

async function reactivateDevice(id) {
  if (!confirm('Bu cihazı aktife almak istediğinize emin misiniz?')) return;
  const res = await post(`/api/admin/devices/${id}/reactivate`, {});
  if (res) loadDevices();
}

// --- KULLANICI YÖNETİMİ ---

async function loadUsers() {
  const data = await get('/api/admin/users');
  if (!data) return;

  const showInactive = document.getElementById('usr-show-inactive').checked;
  const rows = showInactive ? data.filter(u => !u.is_active) : data.filter(u => u.is_active);

  const tbody = document.getElementById('users-tbody');
  if (rows.length === 0) {
    const emptyText = showInactive ? 'Pasife alınan kullanıcı bulunmamaktadır.' : 'Aktif kullanıcı bulunmamaktadır.';
    tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:#aaa">${emptyText}</td></tr>`;
    return;
  }

  tbody.innerHTML = rows.map(u => `
    <tr class="${u.is_active ? '' : 'row-inactive'}">
      <td>${u.id}</td>
      <td>${u.userid}</td>
      <td>${u.full_name}</td>
      <td>${u.is_active
        ? '<span class="badge badge-active">Aktif</span>'
        : '<span class="badge badge-inactive">Pasif</span>'}</td>
      <td>
        ${u.is_active
          ? `<button class="btn-danger" onclick="deactivateUser(${u.id})">Pasife Al</button>`
          : `<button class="btn-success" onclick="reactivateUser(${u.id})">Aktife Al</button>`}
      </td>
    </tr>
  `).join('');
}

async function createUser() {
  const userid = document.getElementById('usr-userid').value.trim();
  const fullName = document.getElementById('usr-fullname').value.trim();
  const password = document.getElementById('usr-password').value;
  const msg = document.getElementById('usr-msg');

  if (!userid || !fullName || !password) {
    showMsg(msg, 'Tüm alanlar zorunlu.', false); return;
  }

  const res = await post('/api/admin/users', { userid, full_name: fullName, password });
  if (res) {
    showMsg(msg, `"${res.full_name}" eklendi.`, true);
    document.getElementById('usr-userid').value = '';
    document.getElementById('usr-fullname').value = '';
    document.getElementById('usr-password').value = '';
    loadUsers();
  } else {
    showMsg(msg, 'Hata oluştu. Kullanıcı ID zaten kayıtlı olabilir.', false);
  }
}

async function deactivateUser(id) {
  if (!confirm('Bu kullanıcıyı pasife almak istediğinize emin misiniz?')) return;
  const res = await del(`/api/admin/users/${id}`);
  if (res) loadUsers();
}

async function reactivateUser(id) {
  if (!confirm('Bu kullanıcıyı aktife almak istediğinize emin misiniz?')) return;
  const res = await post(`/api/admin/users/${id}/reactivate`, {});
  if (res) loadUsers();
}

// --- RAPORLAR ---

const REPORT_PAGE_SIZE = 50;
let reportPage = 1;

function initReportDates() {
  const today = new Date().toISOString().split('T')[0];
  const fromEl = document.getElementById('rep-from');
  const toEl = document.getElementById('rep-to');
  if (!fromEl.value) fromEl.value = today;
  if (!toEl.value) toEl.value = today;
  loadReport(1);
}

async function loadReport(page = 1) {
  const from = document.getElementById('rep-from').value;
  const to = document.getElementById('rep-to').value;
  if (!from || !to) { alert('Tarih aralığı seçin.'); return; }

  reportPage = page;
  const url = `/api/reports/sessions?from=${from}T00:00:00&to=${to}T23:59:59&page=${page}&page_size=${REPORT_PAGE_SIZE}`;
  const data = await get(url);
  if (!data) return;

  const tbody = document.getElementById('reports-tbody');
  if (data.items.length === 0) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#aaa">Kayıt bulunamadı.</td></tr>';
  } else {
    tbody.innerHTML = data.items.map(s => `
      <tr>
        <td>${s.device_label || s.device_serial}</td>
        <td>${s.user_full_name}</td>
        <td>${formatDate(s.checked_out_at)}</td>
        <td>${s.checked_in_at ? formatDate(s.checked_in_at) : '—'}</td>
        <td>${s.duration_minutes ?? '—'}</td>
        <td>${s.checkin_type === 'AUTO' ? 'Otomatik' : s.checkin_type === 'MANUAL' ? 'Manuel' : '—'}</td>
      </tr>
    `).join('');
  }

  renderReportPagination(data.total, data.page, data.page_size);
}

function renderReportPagination(total, page, pageSize) {
  const el = document.getElementById('reports-pagination');
  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  if (total === 0) {
    el.innerHTML = '';
    return;
  }

  el.innerHTML = `
    <button ${page <= 1 ? 'disabled' : ''} onclick="loadReport(${page - 1})">‹ Önceki</button>
    <span>Sayfa ${page} / ${totalPages} — Toplam ${total} kayıt</span>
    <button ${page >= totalPages ? 'disabled' : ''} onclick="loadReport(${page + 1})">Sonraki ›</button>
  `;
}

async function exportReport() {
  const from = document.getElementById('rep-from').value;
  const to = document.getElementById('rep-to').value;
  if (!from || !to) { alert('Tarih aralığı seçin.'); return; }
  window.location.href = `${API}/api/reports/export?from=${from}T00:00:00&to=${to}T23:59:59`;
}

// --- YARDIMCI FONKSİYONLAR ---

async function get(url) {
  try {
    const res = await fetch(API + url);
    if (!res.ok) return null;
    return await res.json();
  } catch { return null; }
}

async function post(url, body) {
  try {
    const res = await fetch(API + url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    if (!res.ok) return null;
    return await res.json();
  } catch { return null; }
}

async function del(url) {
  try {
    const res = await fetch(API + url, { method: 'DELETE' });
    if (!res.ok) return null;
    return await res.json();
  } catch { return null; }
}

function badge(status) {
  const map = {
    CHARGING:    '<span class="badge badge-charging">Şarjda</span>',
    OUT:         '<span class="badge badge-out">Dışarıda</span>',
    INACTIVE:    '<span class="badge badge-inactive">Pasif</span>',
    UNREACHABLE: '<span class="badge badge-unreachable">Ulaşılamıyor</span>',
  };
  return map[status] || status;
}

function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleString('tr-TR');
}

function showMsg(el, text, success) {
  el.textContent = text;
  el.className = 'msg ' + (success ? 'success' : 'error');
}

// Sayfa yüklenince URL'deki path'e göre doğru sayfayı aç
const validPages = ['status', 'map', 'devices', 'users', 'reports'];
const path = window.location.pathname.replace('/', '');
showPage(validPages.includes(path) ? path : 'status');
