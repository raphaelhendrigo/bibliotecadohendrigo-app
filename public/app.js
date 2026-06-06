const app = document.getElementById("cards");
const searchInput = document.getElementById("searchInput");
const resultCount = document.getElementById("resultCount");
let inventory = [];

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  const units = ["KB", "MB", "GB"];
  let value = bytes / 1024;
  let idx = 0;
  while (value >= 1024 && idx < units.length - 1) {
    value /= 1024;
    idx += 1;
  }
  return `${value.toFixed(1)} ${units[idx]}`;
}

function renderCards(items) {
  app.innerHTML = items.length
    ? items.map(renderCard).join("")
    : `<p>Nenhum resultado encontrado.</p>`;
  resultCount.textContent = `${items.length} capa${items.length === 1 ? "" : "s"} exibida${items.length === 1 ? "" : "s"}.`;
}

function renderCard(item) {
  const created = new Date(item.created).toLocaleDateString("pt-BR", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
  return `
    <article class="card">
      <img src="${item.cover_thumb}" alt="Capa ${item.stem}" loading="lazy" />
      <div class="card-body">
        <h2 class="card-title">${item.original_filename}</h2>
        <div class="card-meta">
          <span><strong>stem:</strong> ${item.stem}</span>
          <span><strong>Tamanho:</strong> ${formatBytes(item.bytes)}</span>
          <span><strong>Resolução:</strong> ${item.width}×${item.height}</span>
          <span><strong>Criado em:</strong> ${created}</span>
          <span class="badge">${item.status === "ok" ? "OK" : "Erro"}</span>
        </div>
      </div>
    </article>
  `;
}

function filterInventory(query) {
  if (!query) return inventory;
  const normalized = query.trim().toLowerCase();
  return inventory.filter((item) => {
    return (
      item.stem.toLowerCase().includes(normalized) ||
      item.original_filename.toLowerCase().includes(normalized) ||
      item.extension.toLowerCase().includes(normalized) ||
      (item.error && item.error.toLowerCase().includes(normalized))
    );
  });
}

function update() {
  const query = searchInput.value;
  renderCards(filterInventory(query));
}

async function init() {
  try {
    const response = await fetch("data/inventory.json");
    if (!response.ok) {
      throw new Error(`Falha ao carregar inventário: ${response.status} ${response.statusText}`);
    }
    inventory = await response.json();
    inventory.sort((a, b) => a.stem.localeCompare(b.stem));
    update();
    searchInput.addEventListener("input", update);
  } catch (error) {
    app.innerHTML = `<p>Erro ao carregar o catálogo: ${error.message}</p>`;
    resultCount.textContent = "Não foi possível carregar o inventário.";
    console.error(error);
  }
}

init();
