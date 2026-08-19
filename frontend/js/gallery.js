// Gallery rendering shared by index.html (preview) and gallery.html (full).
async function renderGallery(containerId, limit) {
  const container = document.getElementById(containerId);
  if (!container) return;

  try {
    const data = await api.getGallery();
    const items = limit ? data.items.slice(0, limit) : data.items;

    if (items.length === 0) {
      container.innerHTML = '<p style="text-align:center;color:var(--text-light)">הגלריה בדרך אלינו…</p>';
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
    container.innerHTML = `<p style="text-align:center;color:var(--text-light)">לא ניתן לטעון את הגלריה כרגע (${error.message})</p>`;
  }
}
