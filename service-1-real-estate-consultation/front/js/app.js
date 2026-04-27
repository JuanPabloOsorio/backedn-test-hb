// Simple front-end JS to fetch properties and render them with filters
const API_BASE = 'http://localhost:8000';
const qs = (el) => document.querySelector(el);
const cityEl = qs('#city');
const yearEl = qs('#year');
const statusEl = qs('#status');
const listEl = qs('#list');
const msgEl = qs('#messages');
const resetBtn = qs('#reset');
const STATUS_LABELS = {
  available: 'EN VENTA',
  sold: 'VENDIDA',
  pending: 'PRE VENTA',
  // Spanish underscored keys returned by backend
  en_venta: 'EN VENTA',
  vendido: 'VENDIDA',
  pre_venta: 'PRE VENTA'
};

function setMessage(text, isError = false){
  msgEl.textContent = text;
  msgEl.style.color = isError ? 'crimson' : '';
}

function clearMessage(){ msgEl.textContent = '' }

function normalizeCity(s){
  // remove accents and make lowercase to match backend canonical city names
  if (!s) return s;
  try{
    return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }catch(e){
    return s.toLowerCase();
  }
}

async function fetchProperties(){
  clearMessage();
  listEl.innerHTML = '<p>Cargando...</p>';
  const params = new URLSearchParams();
  if (cityEl.value) params.set('city', normalizeCity(cityEl.value));
  if (yearEl.value) params.set('year_built', yearEl.value);
  if (statusEl.value) params.set('status', statusEl.value);

  const url = `${API_BASE}/properties${params.toString() ? '?'+params.toString() : ''}`;

  try{
    const res = await fetch(url, { mode: 'cors' });
    const text = await res.text().catch(() => '');
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch(e) { data = null; }
    console.log(data)
    if (!res.ok) {
      // Gracefully handle backend NO_RESULTS application error
      if (data && (data?.code === 'NO_RESULTS' || /no properties/i.test(data.message || ''))) {
        renderProperties([]);
        return;
      }
      throw new Error(`Servidor devolvió ${res.status} ${res.statusText} ${text}`);
    }

    // Support different response shapes: array, { properties: [...] }, { results: [...] }
    let list = [];
    if (Array.isArray(data)) {
      list = data;
    } else if (data && Array.isArray(data.properties)) {
      list = data.properties;
    } else if (data && Array.isArray(data.results)) {
      list = data.results;
    }

    renderProperties(list);
  }catch(err){
    listEl.innerHTML = '';
    // provide helpful Spanish error messages including CORS/network hints
    let friendly = 'No se pudo cargar las propiedades. ';
    if (err instanceof TypeError && /failed to fetch/i.test(err.message)){
      friendly += 'Error de red o CORS. Asegúrate de que el backend esté ejecutándose en http://localhost:8000 y que permita solicitudes desde http://localhost:9000.';
    } else {
      friendly += err.message || String(err);
    }
    setMessage(friendly, true);
    console.error(err);
  }
}

function renderProperties(items){
  if (!Array.isArray(items) || items.length === 0){
    listEl.innerHTML = '<p>No se encontraron propiedades.</p>';
    return;
  }
  listEl.innerHTML = '';
  items.forEach(p => {
    const card = document.createElement('article');
    card.className = 'card';
    const title = document.createElement('h3');
    title.textContent = p.address || 'Dirección no disponible';

    const meta = document.createElement('div');
    meta.className = 'meta';
    meta.textContent = p.city ? (p.city.charAt(0).toUpperCase() + p.city.slice(1)) : '';

    const price = document.createElement('div');
    price.className = 'price';
    price.textContent = p.price ? formatCurrency(p.price) : 'Precio N/A';

    const desc = document.createElement('div');
    desc.className = 'description';
    desc.textContent = p.description || '';

    const status = document.createElement('div');
    status.className = 'status';
    const statusLabel = STATUS_LABELS[(p.status || '').toLowerCase()] || (p.status || '').toUpperCase();
    status.innerHTML = `<span class="badge">${statusLabel}</span>`;

    card.appendChild(title);
    card.appendChild(meta);
    card.appendChild(price);
    card.appendChild(desc);
    card.appendChild(status);

    listEl.appendChild(card);
  });
}

function formatCurrency(value){
  try{
    // Colombian pesos formatting (COP)
    return new Intl.NumberFormat('es-CO', {style:'currency',currency:'COP',maximumFractionDigits:0}).format(value);
  }catch(e){return String(value)}
}

function populateFilterOptions(items){
  const cities = new Set();
  items.forEach(p => { if (p.city) cities.add(p.city); });
  const currentCity = cityEl.value;
  // clear except first option
  while (cityEl.options.length > 1) cityEl.remove(1);
  Array.from(cities).sort().forEach(c => {
    const o = document.createElement('option'); o.value = c; o.textContent = c; cityEl.appendChild(o);
  });
  cityEl.value = currentCity;
}

function attachEvents(){
  // city and status: change events
  [cityEl, statusEl].forEach(el => el.addEventListener('change', fetchProperties));
  // year: input event for immediate filtering; sanitize to digits only
  yearEl.addEventListener('input', (e) => { e.target.value = e.target.value.replace(/\D/g, ''); fetchProperties(); });
  resetBtn.addEventListener('click', () => { cityEl.value=''; yearEl.value=''; statusEl.value=''; fetchProperties(); });
}

// initial load
attachEvents();
// fetch initial list and populate filters
fetchProperties();
