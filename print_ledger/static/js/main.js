/* ============================================================
   PrintLedger — Global JS Utilities
   ============================================================ */

// ---- API fetch helper ----
async function api(path, method = 'GET', body = null) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch('/api' + path, opts);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Request failed');
  return data;
}

// ---- Currency formatter ----
function fmt(n) {
  if (n === null || n === undefined) return '₹0';
  return '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

// ---- Date formatter ----
function fmtDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

// ---- Toast ----
function toast(msg, type = 'success') {
  const icons = {
    success: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20,6 9,17 4,12"/></svg>',
    error:   '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>',
    info:    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
  };
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = icons[type] + msg;
  document.getElementById('toastContainer').appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

// ---- Modal ----
function openModal(title, html) {
  document.getElementById('modalTitle').textContent = title;
  document.getElementById('modalBody').innerHTML = html;
  document.getElementById('globalModal').classList.add('open');
  document.getElementById('modalOverlay').classList.add('open');
}

function closeModal() {
  document.getElementById('globalModal').classList.remove('open');
  document.getElementById('modalOverlay').classList.remove('open');
}

// ---- Order status badge ----
function statusBadge(s) {
  const map = {
    pending:     ['badge-amber',  'Pending'],
    in_progress: ['badge-blue',   'In Progress'],
    completed:   ['badge-purple', 'Completed'],
    delivered:   ['badge-green',  'Delivered'],
    cancelled:   ['badge-gray',   'Cancelled']
  };
  const [cls, label] = map[s] || ['badge-gray', s];
  return `<span class="badge ${cls}">${label}</span>`;
}

// ---- Payment method badge ----
function methodBadge(m) {
  const map = {
    cash:          ['badge-green', 'Cash'],
    bank_transfer: ['badge-blue',  'Bank Transfer'],
    upi:           ['badge-accent','UPI'],
    cheque:        ['badge-amber', 'Cheque'],
    other:         ['badge-gray',  'Other']
  };
  const [cls, label] = map[m] || ['badge-gray', m];
  return `<span class="badge ${cls}">${label}</span>`;
}

// ---- Confirm delete ----
function confirmDelete(msg, onConfirm) {
  openModal('Confirm Delete',
    `<p style="color:var(--text2);margin-bottom:24px">${msg}</p>
     <div class="modal-footer" style="padding:0">
       <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
       <button class="btn btn-danger" id="confirmBtn">Delete</button>
     </div>`
  );
  document.getElementById('confirmBtn').onclick = () => { closeModal(); onConfirm(); };
}
