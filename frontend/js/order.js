// Order summary + submission page.
const SUMMARY_LABELS = {
  occasion: 'אירוע',
  guests: 'אורחים',
  shape: 'צורה',
  layers: 'קומות',
  flavor: 'טעם',
  filling: 'מילוי',
  coating: 'ציפוי',
  colors: 'צבעים',
  theme: 'נושא',
  decorations: 'קישוטים',
  cake_text: 'כיתוב',
  requested_date: 'תאריך מבוקש',
};

function loadSelectedVersion() {
  const raw = localStorage.getItem('oshrat_selected_version');
  return raw ? JSON.parse(raw) : null;
}

function renderSummary(version) {
  const spec = version.cake_specification || {};
  document.getElementById('order-image').src = version.image_url;
  document.getElementById('order-price').textContent = version.price ? `₪${version.price}` : '';

  document.getElementById('order-summary').innerHTML = Object.keys(SUMMARY_LABELS)
    .map((key) => {
      const raw = spec[key];
      const value = Array.isArray(raw) ? raw.join(', ') : raw;
      if (value === null || value === undefined || value === '') return '';
      return `<li><span class="label">${SUMMARY_LABELS[key]}</span><span>${value}</span></li>`;
    })
    .join('');

  if (spec.requested_date) {
    document.getElementById('requested-date').value = spec.requested_date;
  }
}

async function submitOrder(event, version) {
  event.preventDefault();
  const errorEl = document.getElementById('order-error');
  const button = document.getElementById('btn-submit');
  errorEl.textContent = '';
  button.disabled = true;
  button.textContent = 'שולחים…';

  try {
    const data = await api.submitOrder({
      session_id: getSessionId(),
      final_version_id: version.id,
      customer_name: document.getElementById('customer-name').value,
      customer_phone: document.getElementById('customer-phone').value,
      customer_email: document.getElementById('customer-email').value,
      requested_date: document.getElementById('requested-date').value,
    });
    localStorage.setItem('oshrat_last_order', JSON.stringify(data.order));
    window.location.href = 'confirmation.html';
  } catch (error) {
    errorEl.textContent = `שליחת ההזמנה נכשלה: ${error.message}`;
    button.disabled = false;
    button.textContent = '📦 שלחו הזמנה לאושרת';
  }
}

function init() {
  const version = loadSelectedVersion();
  if (!version || !version.price) {
    window.location.href = 'designer.html';
    return;
  }
  renderSummary(version);
  document.getElementById('order-form').addEventListener('submit', (event) => submitOrder(event, version));
}

init();
