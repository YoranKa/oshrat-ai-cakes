// Gallery rendering shared by index.html (preview) and gallery.html (full).
async function renderGallery(containerId, limit) {
  const container = document.getElementById(containerId);
  if (!container) return;

  try {
    const data = await api.getGallery();
    const items = limit ? data.items.slice(0, limit) : data.items;

    if (items.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <span class="emoji" aria-hidden="true">🎂</span>
          <p>הגלריה בדרך אלינו — העוגות הראשונות יופיעו כאן בקרוב.</p>
          <p style="margin-top:18px;"><a class="btn btn-primary" href="designer.html">🎨 עצבו עוגה משלכם</a></p>
        </div>`;
      return;
    }

    container.innerHTML = items
      .map(
        (item) => `
        <div class="cake-card">
          <img src="${item.image_url}" alt="${item.title}" loading="lazy" />
          <div class="card-body">
            <h3>${item.title}</h3>
            <p>${item.description || ''}</p>
            <button class="btn btn-primary btn-small" data-spec='${JSON.stringify(item.cake_specification || {})}'>
              עצבו עוגה כזאת
            </button>
          </div>
        </div>`
      )
      .join('');

    container.querySelectorAll('button[data-spec]').forEach((button) => {
      button.addEventListener('click', () => {
        resetSession();
        localStorage.setItem('oshrat_seed_spec', button.dataset.spec);
        window.location.href = 'designer.html';
      });
    });
  } catch (error) {
    container.innerHTML = `
      <div class="empty-state">
        <span class="emoji" aria-hidden="true">😕</span>
        <p>לא ניתן לטעון את הגלריה כרגע (${error.message})</p>
      </div>`;
  }
}
