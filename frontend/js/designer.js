// Designer screen controller: chat flow, spec panel, image generation, versions, pricing.
const SPEC_LABELS = {
  occasion: 'אירוע',
  guests: 'אורחים',
  size: 'גודל',
  shape: 'צורה',
  layers: 'קומות',
  flavor: 'טעם',
  filling: 'מילוי',
  coating: 'ציפוי',
  colors: 'צבעים',
  theme: 'נושא',
  decorations: 'קישוטים',
  cake_text: 'כיתוב',
  complexity: 'מורכבות',
  requested_date: 'תאריך',
};

const state = {
  orderId: localStorage.getItem('oshrat_order_id') || null,
  readyForImage: false,
  readyForPricing: false,
  selectedVersion: null,
  busy: false,
};

const els = {
  input: document.getElementById('chat-input'),
  send: document.getElementById('btn-send'),
  generate: document.getElementById('btn-generate'),
  price: document.getElementById('btn-price'),
  order: document.getElementById('btn-order'),
  newDesign: document.getElementById('btn-new'),
  specList: document.getElementById('spec-list'),
  priceBox: document.getElementById('price-box'),
  priceAmount: document.getElementById('price-amount'),
  versionsSection: document.getElementById('versions-section'),
  versionStrip: document.getElementById('version-strip'),
};

function renderSpec(spec) {
  els.specList.innerHTML = Object.keys(SPEC_LABELS)
    .map((key) => {
      const raw = spec ? spec[key] : null;
      const value = Array.isArray(raw) ? raw.join(', ') : raw;
      const filled = value !== null && value !== undefined && value !== '';
      return `<li><span class="label">${SPEC_LABELS[key]}</span>
        <span class="value ${filled ? '' : 'empty'}">${filled ? value : '—'}</span></li>`;
    })
    .join('');
}

function setButtons() {
  els.generate.disabled = state.busy || !state.readyForImage || !state.orderId;
  els.price.disabled = state.busy || !state.readyForPricing || !state.selectedVersion;
  els.order.disabled = state.busy || !state.selectedVersion || !state.selectedVersion.price;
  els.send.disabled = state.busy;
}

async function refreshVersions() {
  if (!state.orderId) return;
  const data = await api.listVersions(state.orderId);
  if (data.versions.length === 0) return;

  els.versionsSection.hidden = false;
  els.versionStrip.innerHTML = data.versions
    .map(
      (version) => `
      <div class="version-item ${state.selectedVersion && state.selectedVersion.id === version.id ? 'selected' : ''}"
           data-id="${version.id}">
        <img src="${version.image_url}" alt="V${version.version_number}" />
        <div class="v-label">V${version.version_number}${version.price ? ` · ₪${version.price}` : ''}</div>
      </div>`
    )
    .join('');

  els.versionStrip.querySelectorAll('.version-item').forEach((item) => {
    item.addEventListener('click', () => restoreVersion(item.dataset.id, data.versions));
  });
}

function selectVersion(version) {
  state.selectedVersion = version;
  localStorage.setItem('oshrat_selected_version', JSON.stringify(version));
  if (version.price) {
    els.priceBox.hidden = false;
    els.priceAmount.textContent = `₪${version.price}`;
  }
  setButtons();
}

async function restoreVersion(versionId, versions) {
  const version = versions.find((entry) => entry.id === versionId);
  if (!version) return;
  try {
    const data = await api.restoreVersion(state.orderId, versionId);
    renderSpec(data.cake_specification);
    selectVersion(data.version);
    chatUI.addImage(data.version.image_url, data.version.version_number);
    chatUI.addAiMessage(`חזרנו לגרסה V${data.version.version_number}.`, null);
    await refreshVersions();
  } catch (error) {
    chatUI.addAiMessage(`לא הצלחתי לשחזר את הגרסה: ${error.message}`, null);
  }
}

async function sendMessage() {
  const text = els.input.value.trim();
  if (!text || state.busy) return;

  els.input.value = '';
  chatUI.addUserMessage(text);
  state.busy = true;
  setButtons();
  chatUI.showTyping();

  try {
    const data = await api.chat(getSessionId(), text);
    state.orderId = data.order_id;
    localStorage.setItem('oshrat_order_id', data.order_id);
    state.readyForImage = data.ready_for_image;
    state.readyForPricing = data.ready_for_pricing;

    chatUI.hideTyping();
    chatUI.addAiMessage(data.message, data.french_word);
    renderSpec(data.cake_specification);
  } catch (error) {
    chatUI.hideTyping();
    chatUI.addAiMessage(`משהו השתבש: ${error.message}`, null);
  } finally {
    state.busy = false;
    setButtons();
    els.input.focus();
  }
}

async function generateImage() {
  if (state.busy || !state.orderId) return;
  state.busy = true;
  setButtons();
  chatUI.showTyping();
  chatUI.hideTyping();
  chatUI.addAiMessage('רק רגע, אני מציירת את העוגה שלך… 🎨', null);

  try {
    const data = await api.generateImage(state.orderId);
    chatUI.addImage(data.version.image_url, data.version.version_number);
    selectVersion(data.version);
    await refreshVersions();
  } catch (error) {
    chatUI.addAiMessage(`יצירת ההדמיה נכשלה: ${error.message}`, null);
  } finally {
    state.busy = false;
    setButtons();
  }
}

async function calculatePrice() {
  if (state.busy || !state.selectedVersion) return;
  state.busy = true;
  setButtons();

  try {
    const data = await api.calculatePrice(state.orderId, state.selectedVersion.id);
    selectVersion({ ...state.selectedVersion, price: data.final_price });
    chatUI.addAiMessage(`המחיר הסופי לעוגה: ₪${data.final_price} 🎉 אפשר להמשיך להזמנה!`, null);
    await refreshVersions();
  } catch (error) {
    chatUI.addAiMessage(`חישוב המחיר נכשל: ${error.message}`, null);
  } finally {
    state.busy = false;
    setButtons();
  }
}

function goToOrder() {
  if (!state.selectedVersion) return;
  window.location.href = 'order.html';
}

function startNewDesign() {
  resetSession();
  localStorage.removeItem('oshrat_seed_spec');
  window.location.reload();
}

function init() {
  renderSpec(null);
  setButtons();

  const seed = localStorage.getItem('oshrat_seed_spec');
  const greeting = seed
    ? 'איזו בחירה מקסימה! ראיתי את העוגה שאהבתם בגלריה. ספרו לי למי היא מיועדת ולאיזה אירוע? 🎂'
    : 'שלום! אני מעצבת העוגות של אושרת 🎂 ספרו לי — לאיזה אירוע העוגה, ומה אתם מדמיינים?';
  chatUI.addAiMessage(greeting, { word: 'bonjour', translation: 'שלום' });

  if (seed) {
    const spec = JSON.parse(seed);
    const parts = [];
    if (spec.theme) parts.push(`בנושא ${spec.theme}`);
    if (spec.shape) parts.push(`בצורת ${spec.shape}`);
    if (spec.colors) parts.push(`בצבעים ${spec.colors.join(', ')}`);
    if (parts.length) els.input.value = `אני רוצה עוגה ${parts.join(', ')}`;
    localStorage.removeItem('oshrat_seed_spec');
  }

  els.send.addEventListener('click', sendMessage);
  els.input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') sendMessage();
  });
  els.generate.addEventListener('click', generateImage);
  els.price.addEventListener('click', calculatePrice);
  els.order.addEventListener('click', goToOrder);
  els.newDesign.addEventListener('click', startNewDesign);

  if (state.orderId) refreshVersions().catch(() => {});
  els.input.focus();
}

init();
