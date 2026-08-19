// Admin area: login, orders list, order details, approve/reject.
const SPEC_LABELS_HE = {
  occasion: 'אירוע', guests: 'אורחים', size: 'גודל', shape: 'צורה', layers: 'קומות',
  flavor: 'טעם', filling: 'מילוי', coating: 'ציפוי', colors: 'צבעים', theme: 'נושא',
  decorations: 'קישוטים', cake_text: 'כיתוב', complexity: 'מורכבות',
  requested_date: 'תאריך', special_requests: 'בקשות מיוחדות',
};

const STATUS_HE = {
  PENDING_APPROVAL: 'ממתינה',
  APPROVED: 'אושרה',
  REJECTED: 'נדחתה',
};

function adminToken() {
  return sessionStorage.getItem('oshrat_admin_token');
}

function requireLogin() {
  if (!adminToken()) window.location.href = 'login.html';
}

function bindLogout() {
  const link = document.getElementById('logout-link');
  if (link) {
    link.addEventListener('click', (event) => {
      event.preventDefault();
      sessionStorage.removeItem('oshrat_admin_token');
      window.location.href = 'login.html';
    });
  }
}

function kvRow(label, value) {
  return `<div class="kv"><span class="label">${label}</span><span>${value ?? '—'}</span></div>`;
}

// ---------- Login page ----------
function adminInitLogin() {
  document.getElementById('login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const errorEl = document.getElementById('login-error');
    errorEl.textContent = '';
    try {
      const data = await api.adminLogin(
        document.getElementById('username').value,
        document.getElementById('password').value
      );
      sessionStorage.setItem('oshrat_admin_token', data.token);
      window.location.href = 'orders.html';
    } catch (error) {
      errorEl.textContent = `הכניסה נכשלה: ${error.message}`;
    }
  });
}

// ---------- Orders list ----------
async function loadOrders(status) {
  const body = document.getElementById('orders-body');
  const errorEl = document.getElementById('orders-error');
  errorEl.textContent = '';
  try {
    const data = await api.adminOrders(adminToken(), status);
    if (data.orders.length === 0) {
      body.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--text-light)">אין הזמנות</td></tr>';
      return;
    }
    body.innerHTML = data.orders
      .map(
        (order) => `
        <tr data-id="${order.id}">
          <td>${order.image_url ? `<img src="${order.image_url}" alt="" />` : '—'}</td>
          <td>${order.customer_name || '—'}<br/><small>${order.customer_phone || ''}</small></td>
          <td>${order.requested_date || '—'}</td>
          <td>${order.final_price ? `₪${order.final_price}` : '—'}</td>
          <td><span class="status-badge status-${order.status}">${STATUS_HE[order.status] || order.status}</span></td>
          <td>${new Date(order.created_at).toLocaleDateString('he-IL')}</td>
        </tr>`
      )
      .join('');
    body.querySelectorAll('tr[data-id]').forEach((row) => {
      row.addEventListener('click', () => {
        window.location.href = `order-details.html?id=${row.dataset.id}`;
      });
    });
  } catch (error) {
    if (String(error.message).includes('token') || String(error.message).includes('401')) {
      window.location.href = 'login.html';
      return;
    }
    errorEl.textContent = `טעינת ההזמנות נכשלה: ${error.message}`;
  }
}

function adminInitOrders() {
  requireLogin();
  bindLogout();
  const filters = document.getElementById('status-filters');
  filters.querySelectorAll('button').forEach((button) => {
    button.addEventListener('click', () => {
      filters.querySelectorAll('button').forEach((other) => other.classList.remove('active'));
      button.classList.add('active');
      loadOrders(button.dataset.status);
    });
  });
  loadOrders('');
}

// ---------- Order details ----------
async function adminInitOrderDetails() {
  requireLogin();
  bindLogout();
  const orderId = new URLSearchParams(window.location.search).get('id');
  const errorEl = document.getElementById('details-error');
  if (!orderId) {
    window.location.href = 'orders.html';
    return;
  }

  try {
    const data = await api.adminOrderDetails(adminToken(), orderId);
    renderOrderDetails(data);
    bindDecisionButtons(orderId, data.order.status);
  } catch (error) {
    errorEl.textContent = `טעינת ההזמנה נכשלה: ${error.message}`;
  }
}

function renderOrderDetails(data) {
  const { order, cake_specification: spec, conversation, versions, final_version: finalVersion } = data;

  document.getElementById('order-title').innerHTML =
    `הזמנה <small>${order.id}</small> <span class="status-badge status-${order.status}">${STATUS_HE[order.status] || order.status}</span>`;

  if (finalVersion && finalVersion.image_url) {
    const image = document.getElementById('final-image');
    image.src = finalVersion.image_url;
    image.hidden = false;
  }

  document.getElementById('customer-info').innerHTML =
    kvRow('שם', order.customer_name) +
    kvRow('טלפון', order.customer_phone) +
    kvRow('אימייל', order.customer_email) +
    kvRow('תאריך מבוקש', order.requested_date);

  const breakdown = finalVersion && finalVersion.pricing_breakdown ? finalVersion.pricing_breakdown : null;
  document.getElementById('pricing-info').innerHTML =
    kvRow('מחיר סופי', order.final_price ? `₪${order.final_price}` : null) +
    kvRow('שיטת תמחור', order.pricing_method === 'agent' ? 'סוכן AI' : 'מנוע חוקים') +
    (breakdown
      ? kvRow('חומרים', `₪${breakdown.materials}`) +
        kvRow('עבודה', `₪${breakdown.labor_cost}`) +
        kvRow('מורכבות', `₪${breakdown.complexity_cost}`) +
        kvRow('תוספות', `₪${breakdown.extras}`)
      : '');

  document.getElementById('spec-info').innerHTML = Object.keys(SPEC_LABELS_HE)
    .map((key) => {
      const raw = spec[key];
      const value = Array.isArray(raw) ? raw.join(', ') : raw;
      return value ? kvRow(SPEC_LABELS_HE[key], value) : '';
    })
    .join('');

  document.getElementById('conversation-log').innerHTML = conversation
    .map((entry) => `<div class="msg ${entry.role === 'user' ? 'user' : 'ai'}">${entry.message}</div>`)
    .join('');

  document.getElementById('versions-grid').innerHTML = versions
    .map(
      (version) => `
      <div class="version-item">
        <img src="${version.image_url}" alt="V${version.version_number}" />
        <div class="v-label">V${version.version_number}${version.price ? ` · ₪${version.price}` : ''}</div>
      </div>`
    )
    .join('');
}

function bindDecisionButtons(orderId, status) {
  const approveBtn = document.getElementById('btn-approve');
  const rejectBtn = document.getElementById('btn-reject');
  const errorEl = document.getElementById('details-error');

  if (status !== 'PENDING_APPROVAL') {
    approveBtn.disabled = true;
    rejectBtn.disabled = true;
    return;
  }

  approveBtn.addEventListener('click', async () => {
    approveBtn.disabled = true;
    try {
      await api.adminApprove(adminToken(), orderId);
      window.location.reload();
    } catch (error) {
      errorEl.textContent = `האישור נכשל: ${error.message}`;
      approveBtn.disabled = false;
    }
  });

  rejectBtn.addEventListener('click', async () => {
    rejectBtn.disabled = true;
    try {
      await api.adminReject(adminToken(), orderId, document.getElementById('admin-note').value || null);
      window.location.reload();
    } catch (error) {
      errorEl.textContent = `הדחייה נכשלה: ${error.message}`;
      rejectBtn.disabled = false;
    }
  });
}
