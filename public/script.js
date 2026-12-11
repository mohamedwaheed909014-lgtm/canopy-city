// ---------- Language ----------
const LANG_KEY = "fasilty-lang";
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
};
let lang = store.get(LANG_KEY) === "en" ? "en" : "ar";
const ui = () => window.UI[lang];

// Capture the Arabic text that's written in the HTML, so we can switch back to it.
const AR = {};
document.querySelectorAll("[data-i18n]").forEach((el) => { AR[el.dataset.i18n] = el.textContent; });
document.querySelectorAll("[data-i18n-html]").forEach((el) => { AR[el.dataset.i18nHtml] = el.innerHTML; });
document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => { AR[el.dataset.i18nPlaceholder] = el.placeholder; });
const t = (key) => (lang === "en" ? window.I18N_EN[key] : AR[key]) ?? key;

const locale = () => (lang === "ar" ? "ar-EG" : "en-EG");
const fmtNum = (n) => Number(n).toLocaleString(locale());
const fmtEGP = (n) => new Intl.NumberFormat(locale(), { style: "currency", currency: "EGP", maximumFractionDigits: 0 }).format(n);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const langBtn = document.getElementById("langBtn");
function applyLang() {
  const root = document.documentElement;
  root.lang = lang;
  root.dir = lang === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-html]").forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => { el.placeholder = t(el.dataset.i18nPlaceholder); });
  document.title = t("meta.title");
  langBtn.textContent = ui().langBtn;
  langBtn.lang = lang === "ar" ? "en" : "ar";
  document.querySelectorAll(".num").forEach((el, i) => { el.textContent = fmtNum(i + 1); });
  renderHoodChips();
  renderHoodCard();
  renderMap();
  renderHoodOptions();
  renderPlans();
  renderFilters();
  renderTrees();
  renderCart();
  renderWhere();
  renderEvent();
  // Leave messages from the other language behind.
  document.querySelectorAll(".form-msg").forEach((m) => { m.textContent = ""; });
}
langBtn.addEventListener("click", () => {
  lang = lang === "ar" ? "en" : "ar";
  store.set(LANG_KEY, lang);
  applyLang();
});

// ---------- Mobile menu ----------
const menuBtn = document.querySelector(".menu-btn");
const links = document.querySelector(".links");
menuBtn.addEventListener("click", () => {
  const open = links.classList.toggle("open");
  menuBtn.setAttribute("aria-expanded", open);
});
links.addEventListener("click", (e) => {
  if (e.target.tagName === "A") links.classList.remove("open");
});

// ---------- Greater Cairo map (Google Maps satellite) ----------
// The list of areas is in areas.js (shared with the server).
const AREA = { lat: 30.05, lng: 31.33, zoom: 10 };
const { REGIONS, hoods } = window.FASILTY_AREAS;
const gmap = document.getElementById("gmap");
const hoodChips = document.getElementById("hoodChips");
const regionTabs = document.getElementById("regionTabs");
const card = document.getElementById("hoodCard");
const gmapLink = document.getElementById("gmapLink");
let selectedRegion = "new";
let selectedHood = null;
let mapType = "k"; // k = satellite, m = street map

function renderMap() {
  const v = selectedHood || AREA;
  const params = new URLSearchParams({ q: `${v.lat},${v.lng}`, z: v.zoom, t: mapType, hl: lang, output: "embed" });
  const src = "https://maps.google.com/maps?" + params;
  if (gmap.src !== src) gmap.src = src;
  gmap.title = selectedHood ? selectedHood.name[lang] : ui().mapTitle;
  gmapLink.href = `https://www.google.com/maps/@${v.lat},${v.lng},${v.zoom}z/data=!3m1!1e3`;
  document.querySelectorAll("[data-maptype]").forEach((b) => {
    const on = b.dataset.maptype === mapType;
    b.classList.toggle("active", on);
    b.setAttribute("aria-pressed", on);
  });
}
function renderHoodChips() {
  regionTabs.innerHTML = REGIONS.map((r) => {
    const n = hoods.filter((h) => h.region === r.id).length;
    const on = r.id === selectedRegion;
    return `<button type="button" data-region="${r.id}" class="${on ? "active" : ""}" aria-pressed="${on}">${esc(r.name[lang])} <span class="chip-count">${fmtNum(n)}</span></button>`;
  }).join("");
  hoodChips.innerHTML = hoods.filter((h) => h.region === selectedRegion).map((h) => `
    <button type="button" class="hood-chip ${h.status}${selectedHood === h ? " active" : ""}" data-hood="${h.id}" aria-pressed="${selectedHood === h}">
      <i></i>${esc(h.name[lang])}${h.status === "soon" ? ` <small>${esc(ui().status.soon)}</small>` : ""}
    </button>`).join("");
}
function renderHoodCard() {
  const h = selectedHood;
  if (!h) {
    card.innerHTML = `<h3>${esc(t("map.pick"))}</h3><p>${esc(t("map.pickHint"))}</p>`;
    return;
  }
  const region = REGIONS.find((r) => r.id === h.region);
  card.innerHTML = `
    <h3>${esc(h.name[lang])} <small class="hood-region">${esc(region.name[lang])}</small></h3>
    <p class="status ${h.status}">${ui().status[h.status]}</p>
    <p>${h.status === "open" ? ui().hoodOpen : ui().hoodSoon}</p>`;
}
// Area dropdowns (join form), grouped by region.
function renderHoodOptions() {
  const sel = document.getElementById("hoodSelect");
  const current = sel.value;
  sel.innerHTML = REGIONS.map((r) => `<optgroup label="${esc(r.name[lang])}">${
    hoods.filter((h) => h.region === r.id).map((h) => `<option value="${h.id}">${esc(h.name[lang])}</option>`).join("")
  }</optgroup>`).join("") + `<option value="other">${esc(ui().elsewhere)}</option>`;
  if (current) sel.value = current;
}
regionTabs.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-region]");
  if (!btn || btn.dataset.region === selectedRegion) return;
  selectedRegion = btn.dataset.region;
  renderHoodChips();
});
hoodChips.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-hood]");
  if (!btn) return;
  const h = hoods.find((x) => x.id === btn.dataset.hood);
  selectedHood = selectedHood === h ? null : h; // tap again to go back to all of Greater Cairo
  renderHoodChips();
  renderHoodCard();
  renderMap();
  if (selectedHood) {
    document.getElementById("hoodSelect").value = h.id;
    if (!where.area) { where.area = h.id; saveWhere(); orderArea.value = h.id; }
  }
});
document.querySelectorAll("[data-maptype]").forEach((b) =>
  b.addEventListener("click", () => { mapType = b.dataset.maptype; renderMap(); })
);

// ---------- Plans (where new trees go) ----------
let PLANS = null; // from plans.json
let selectedPlan = "home"; // location used when adding a tree to the cart
const planGrid = document.getElementById("planGrid");
const planById = (id) => PLANS && PLANS.plans.find((p) => p.id === id);

// Same pricing rules as the server (server.js); the server's numbers are what's charged.
const treePrice = (tr) => tr.sapling_egp;
const serviceFee = (n) => PLANS.service_fee.find((t) => t.max_trees == null || n <= t.max_trees).egp;
const monthlyCare = (n) => PLANS.care_fee.find((t) => t.max_trees == null || n <= t.max_trees).egp;

function planPriceHTML(p) {
  const u = ui().plan;
  const fees = PLANS.service_fee.map((t) => t.egp);
  let html = `<span class="from">${u.treePrice}</span><span class="plus">${u.service(fmtEGP(Math.min(...fees)), fmtEGP(Math.max(...fees)))}</span>`;
  if (p.care) {
    const care = PLANS.care_fee.map((t) => t.egp);
    html += `<span class="plus">${u.perMonth(fmtEGP(Math.min(...care)), fmtEGP(Math.max(...care)))}</span>`
      + `<span class="extra">${u.extraTree()}</span>`;
  } else {
    html += `<span class="extra">${u.once}</span>`;
  }
  return html;
}
function renderPlans() {
  if (!PLANS) return;
  const u = ui().plan;
  planGrid.innerHTML = PLANS.plans.map((p) => `
    <label class="plan-card${p.featured ? " featured" : ""}">
      <input type="radio" name="plan" value="${p.id}" ${p.id === selectedPlan ? "checked" : ""}>
      ${p.featured ? `<span class="badge">${u.popular}</span>` : ""}
      <h3>${esc(p.name[lang])}</h3>
      <p class="tagline">${esc(p.tagline[lang])}</p>
      <p class="plan-price">${planPriceHTML(p)}</p>
      <ul>${p.features[lang].map((f) => `<li>${esc(f)}</li>`).join("")}${(p.excluded ? p.excluded[lang] : []).map((f) => `<li class="no">${esc(f)}</li>`).join("")}</ul>
      <span class="pick">${p.id === selectedPlan ? u.chosen : u.choose}</span>
    </label>`).join("");
}
planGrid.addEventListener("change", (e) => {
  if (e.target.name !== "plan") return;
  selectedPlan = e.target.value;
  renderPlans();
  renderTrees();
});

// ---------- Trees ----------
let trees = [];
const grid = document.getElementById("treeGrid");
const treeById = (id) => trees.find((tr) => tr.id === id);
const level = (kind, v) => (v === "medium" && kind !== "water" ? ui()[kind + "Medium"] : ui().levels[v]);

const FILTERS = {
  all: () => true,
  home: (tr) => tr.fit === "home",
  water: (tr) => tr.water === "low" || tr.water === "verylow",
  shade: (tr) => tr.shade === "dense",
  fruit: (tr) => tr.tags.includes("fruit"),
  flowers: (tr) => tr.tags.includes("flowers"),
  native: (tr) => tr.tags.includes("native"),
};
let activeFilter = "all";
const filterBar = document.getElementById("treeFilters");

function renderFilters() {
  if (!trees.length) return;
  filterBar.innerHTML = Object.keys(FILTERS).map((f) => `
    <button type="button" class="chip${f === activeFilter ? " active" : ""}" data-filter="${f}" aria-pressed="${f === activeFilter}">
      ${ui().filters[f]} <span class="chip-count">${fmtNum(trees.filter(FILTERS[f]).length)}</span></button>`).join("");
}
filterBar.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-filter]");
  if (!btn) return;
  activeFilter = btn.dataset.filter;
  renderFilters();
  renderTrees();
});

function renderTrees() {
  if (!trees.length || !PLANS) return;
  const u = ui();
  grid.innerHTML = trees.filter(FILTERS[activeFilter]).map((tr) => {
    const n = cartCountFor(tr.id);
    return `
    <article class="tree-card${n ? " in-cart" : ""}">
      <figure class="tree-photo">
        <img src="${esc(tr.image)}" alt="${esc(tr.name[lang])} (${esc(tr.sci)})" loading="lazy" width="960" height="640">
        <span class="fit ${tr.fit}">${u.fit[tr.fit]}</span>
        ${n ? `<span class="in-cart-badge">${u.cart.inCart(fmtNum(n))}</span>` : ""}
        <figcaption><a href="${esc(tr.credit.source)}" target="_blank" rel="noopener" dir="ltr">📷 ${esc(tr.credit.artist)} · ${esc(tr.credit.license)}</a></figcaption>
      </figure>
      <div class="tree-body">
        <div class="tree-head">
          <h3>${esc(tr.name[lang])}</h3>
          <span class="price">${fmtEGP(treePrice(tr))}${tr.price_source && tr.price_source.estimate ? `<small class="est">${u.estimate}</small>` : ""}</span>
        </div>
        <p class="sci" dir="ltr">${esc(tr.sci)}</p>
        <p class="desc">${esc(tr.desc[lang])}</p>
        <ul class="facts">
          <li><span>📏 ${u.height}</span><b>${esc(tr.height[lang])}</b></li>
          <li><span>💧 ${u.water}</span><b>${level("water", tr.water)}</b></li>
          <li><span>🌳 ${u.shade}</span><b>${level("shade", tr.shade)}</b></li>
          <li><span>⚡ ${u.growth}</span><b>${level("growth", tr.growth)}</b></li>
        </ul>
        <p class="best">📍 ${u.bestFor}: ${esc(tr.best[lang])}</p>
        <button type="button" class="pick add-btn" data-add="${tr.id}">${n ? u.cart.addMore : u.cart.add} <small>· ${esc(planById(selectedPlan).name[lang])}</small></button>
      </div>
    </article>`;
  }).join("");
}
grid.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-add]");
  if (!btn) return;
  addToCart(btn.dataset.add, selectedPlan);
});

// ---------- Cart ----------
// Items: [{ tree, location, qty }]. Kept in this browser so a refresh doesn't empty it.
const CART_KEY = "fasilty-cart";
let cart = [];
try { cart = JSON.parse(store.get(CART_KEY) || "[]"); } catch { cart = []; }
if (!Array.isArray(cart)) cart = [];
const saveCart = () => store.set(CART_KEY, JSON.stringify(cart));
const maxTrees = () => (PLANS && PLANS.max_trees_per_order) || 30;
const cartTrees = () => cart.reduce((n, i) => n + i.qty, 0);
const homeTrees = () => cart.filter((i) => planById(i.location) && planById(i.location).care).reduce((n, i) => n + i.qty, 0);
const cartCountFor = (treeId) => cart.filter((i) => i.tree === treeId).reduce((n, i) => n + i.qty, 0);

const cartEl = document.getElementById("cart");
const cartOverlay = document.getElementById("cartOverlay");
const cartBtn = document.getElementById("cartBtn");
const cartCount = document.getElementById("cartCount");
const cartItemsEl = document.getElementById("cartItems");
const cartSum = document.getElementById("cartSum");
const toast = document.getElementById("toast");
const sponsorMsg = document.getElementById("sponsorMsg");
const checkoutBtn = document.getElementById("checkoutBtn");
const showSponsorMsg = (text, isError) => {
  sponsorMsg.textContent = text;
  sponsorMsg.classList.toggle("error", !!isError);
};

let toastTimer;
function showToast(text) {
  toast.innerHTML = `<span>${esc(text)}</span> <button type="button" data-open-cart>${esc(ui().cart.view)}</button>`;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3500);
}
toast.addEventListener("click", (e) => { if (e.target.closest("[data-open-cart]")) { toast.hidden = true; openCart(); } });

function addToCart(treeId, location) {
  if (cartTrees() >= maxTrees()) { showToast(ui().cart.max(fmtNum(maxTrees()))); return; }
  const line = cart.find((i) => i.tree === treeId && i.location === location);
  if (line) line.qty += 1; else cart.push({ tree: treeId, location, qty: 1 });
  saveCart();
  renderCart();
  renderTrees();
  cartBtn.classList.remove("bump"); void cartBtn.offsetWidth; cartBtn.classList.add("bump");
  showToast(ui().cart.added(treeById(treeId).name[lang], planById(location).name[lang]));
}
function changeQty(index, step) {
  const line = cart[index];
  if (!line) return;
  if (step > 0 && cartTrees() >= maxTrees()) { showSponsorMsg(ui().cart.max(fmtNum(maxTrees())), true); return; }
  line.qty += step;
  if (line.qty <= 0) cart.splice(index, 1);
  saveCart(); renderCart(); renderTrees();
}
function changeLocation(index, location) {
  const line = cart[index];
  if (!line || line.location === location) return;
  // Merge with an existing line for the same tree in the new place.
  const other = cart.findIndex((i, k) => k !== index && i.tree === line.tree && i.location === location);
  if (other >= 0) { cart[other].qty += line.qty; cart.splice(index, 1); }
  else line.location = location;
  saveCart(); renderCart(); renderTrees();
}

function renderCart() {
  if (!PLANS || !trees.length) return;
  // Drop anything that no longer exists (e.g. a tree removed from the catalog).
  cart = cart.filter((i) => treeById(i.tree) && planById(i.location) && i.qty > 0);
  const n = cartTrees();
  cartCount.textContent = fmtNum(n);
  cartCount.hidden = n === 0;
  document.getElementById("cartEmpty").hidden = n > 0;
  document.getElementById("cartFoot").hidden = n === 0;
  document.getElementById("cartWhere").hidden = n === 0;
  const C = ui().cart;

  cartItemsEl.innerHTML = cart.map((i, k) => {
    const tr = treeById(i.tree);
    return `
    <li class="cart-item">
      <img src="${esc(tr.image)}" alt="" width="64" height="64">
      <div class="ci-main">
        <div class="ci-top"><strong>${esc(tr.name[lang])}</strong><span>${fmtEGP(treePrice(tr) * i.qty)}</span></div>
        <div class="seg ci-where" role="group" aria-label="${C.where}">
          ${PLANS.plans.map((p) => `<button type="button" data-loc="${p.id}" data-i="${k}" class="${p.id === i.location ? "active" : ""}" aria-pressed="${p.id === i.location}">${esc(p.name[lang])}</button>`).join("")}
        </div>
        <div class="ci-bottom">
          <div class="qty">
            <button type="button" data-step="-1" data-i="${k}" aria-label="−">−</button>
            <output>${fmtNum(i.qty)}</output>
            <button type="button" data-step="1" data-i="${k}" aria-label="+">+</button>
          </div>
          <span class="ci-unit">${fmtNum(i.qty)} × ${fmtEGP(treePrice(tr))}</span>
          <button type="button" class="ci-remove" data-remove="${k}">${C.remove}</button>
        </div>
      </div>
    </li>`;
  }).join("");

  if (!n) { cartSum.innerHTML = ""; return; }
  const treesTotal = cart.reduce((s, i) => s + treePrice(treeById(i.tree)) * i.qty, 0);
  const fee = serviceFee(n);
  const h = homeTrees();
  const monthly = h ? monthlyCare(h) : 0;
  cartSum.innerHTML = `
    <div><dt>${C.trees(fmtNum(n))}</dt><dd>${fmtEGP(treesTotal)}</dd></div>
    <div><dt>${C.service(fmtNum(n))}</dt><dd>${fmtEGP(fee)}</dd></div>
    ${h ? `<div><dt>${C.firstMonth(fmtNum(h))}</dt><dd>${fmtEGP(monthly)}</dd></div>` : ""}
    <div class="cart-total"><dt>${C.today}</dt><dd>${fmtEGP(treesTotal + fee + monthly)}</dd></div>
    ${h ? `<p class="cart-monthly">${C.thenMonthly(fmtEGP(monthly))}</p>` : ""}`;
}
cartItemsEl.addEventListener("click", (e) => {
  const step = e.target.closest("[data-step]");
  if (step) return changeQty(+step.dataset.i, +step.dataset.step);
  const loc = e.target.closest("[data-loc]");
  if (loc) return changeLocation(+loc.dataset.i, loc.dataset.loc);
  const rm = e.target.closest("[data-remove]");
  if (rm) { cart.splice(+rm.dataset.remove, 1); saveCart(); renderCart(); renderTrees(); }
});

// ---------- Planting location (sent with the order) ----------
// Kept in this browser like the cart, so a canceled checkout doesn't lose it.
const WHERE_KEY = "fasilty-where";
let where = { area: "", address: "", lat: null, lng: null };
try { where = { ...where, ...JSON.parse(store.get(WHERE_KEY) || "{}") }; } catch { /* keep defaults */ }
const saveWhere = () => store.set(WHERE_KEY, JSON.stringify(where));
const orderArea = document.getElementById("orderArea");
const orderAddress = document.getElementById("orderAddress");
const pinBtn = document.getElementById("pinBtn");
const pinStatus = document.getElementById("pinStatus");
const hasPin = () => Number.isFinite(where.lat) && Number.isFinite(where.lng);
const pinUrl = () => `https://www.google.com/maps?q=${where.lat},${where.lng}`;

function renderWhere() {
  const C = ui().cart;
  orderArea.innerHTML = `<option value="">${esc(C.chooseArea)}</option>` + REGIONS.map((r) => `<optgroup label="${esc(r.name[lang])}">${
    hoods.filter((h) => h.region === r.id).map((h) => `<option value="${h.id}">${esc(h.name[lang])}</option>`).join("")
  }</optgroup>`).join("") + `<option value="other">${esc(ui().elsewhere)}</option>`;
  orderArea.value = where.area;
  if (orderArea.value !== where.area) where.area = "";
  if (document.activeElement !== orderAddress) orderAddress.value = where.address;
  renderPin();
}
function renderPin(state) {
  const C = ui().cart;
  pinStatus.classList.toggle("error", state === "error" || state === "far");
  pinBtn.disabled = state === "busy";
  if (state === "busy") pinStatus.textContent = C.pinning;
  else if (state === "error") pinStatus.textContent = C.pinFailed;
  else if (state === "far") pinStatus.textContent = C.pinFar;
  else if (hasPin()) pinStatus.innerHTML = `${esc(C.pinned)} <a href="${pinUrl()}" target="_blank" rel="noopener">${esc(C.pinView)}</a> <button type="button" data-pin-clear>${esc(C.pinClear)}</button>`;
  else pinStatus.textContent = "";
}
orderArea.addEventListener("change", () => { where.area = orderArea.value; orderArea.classList.remove("invalid"); saveWhere(); });
orderAddress.addEventListener("input", () => { where.address = orderAddress.value; orderAddress.classList.remove("invalid"); saveWhere(); });
pinStatus.addEventListener("click", (e) => {
  if (!e.target.closest("[data-pin-clear]")) return;
  where.lat = where.lng = null; saveWhere(); renderPin();
});
pinBtn.addEventListener("click", () => {
  if (!navigator.geolocation) return renderPin("error");
  renderPin("busy");
  navigator.geolocation.getCurrentPosition((pos) => {
    const { latitude: lat, longitude: lng } = pos.coords;
    // Egypt only (roughly its bounding box).
    if (lat < 22 || lat > 32 || lng < 24.5 || lng > 37) return renderPin("far");
    where.lat = Math.round(lat * 1e5) / 1e5;
    where.lng = Math.round(lng * 1e5) / 1e5;
    saveWhere(); renderPin();
  }, () => renderPin("error"), { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 });
});
// Returns an error message, or "" when the location is complete.
function checkWhere() {
  const C = ui().cart;
  where.address = orderAddress.value.trim();
  const areaOk = !!where.area, addrOk = where.address.length >= 5;
  orderArea.classList.toggle("invalid", !areaOk);
  orderAddress.classList.toggle("invalid", !addrOk);
  if (!areaOk) { orderArea.focus(); return C.needArea; }
  if (!addrOk) { orderAddress.focus(); return C.needAddress; }
  return "";
}

function openCart() {
  cartEl.hidden = false; cartOverlay.hidden = false;
  document.body.classList.add("cart-open");
  cartBtn.setAttribute("aria-expanded", "true");
  document.getElementById("cartClose").focus();
}
function closeCart() {
  cartEl.hidden = true; cartOverlay.hidden = true;
  document.body.classList.remove("cart-open");
  cartBtn.setAttribute("aria-expanded", "false");
  cartBtn.focus();
}
cartBtn.addEventListener("click", () => (cartEl.hidden ? openCart() : closeCart()));
document.getElementById("cartClose").addEventListener("click", closeCart);
cartOverlay.addEventListener("click", closeCart);
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !cartEl.hidden) closeCart(); });

Promise.all([fetch("plans.json"), fetch("trees.json")])
  .then(async ([pr, tr]) => {
    if (!pr.ok || !tr.ok) throw new Error();
    PLANS = await pr.json();
    trees = await tr.json();
    renderPlans(); renderFilters(); renderTrees(); renderCart();
  })
  .catch(() => { planGrid.innerHTML = `<p class="form-msg error">${ui().treesFailed}</p>`; });

// ---------- Stripe checkout ----------
checkoutBtn.addEventListener("click", async () => {
  if (!cart.length) return;
  const whereProblem = checkWhere();
  if (whereProblem) { showSponsorMsg(whereProblem, true); return; }
  saveWhere();
  checkoutBtn.disabled = true;
  checkoutBtn.textContent = ui().opening;
  showSponsorMsg("");
  try {
    const res = await fetch("/api/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        items: cart.map(({ tree, location, qty }) => ({ tree, location, qty })),
        dedication: document.getElementById("dedication").value,
        where: { area: where.area, address: where.address, ...(hasPin() ? { lat: where.lat, lng: where.lng } : {}) },
        lang,
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (res.status === 503) throw new Error(ui().notConfigured);
    if (!res.ok || !data.url) throw new Error(lang === "en" && data.error ? data.error : ui().checkoutFailed);
    window.location.href = data.url; // Stripe-hosted checkout page
  } catch (err) {
    // A network failure has no useful message of its own.
    showSponsorMsg(err instanceof TypeError ? ui().checkoutFailed : err.message, true);
    checkoutBtn.disabled = false;
    checkoutBtn.textContent = t("form.pay");
  }
});

// ---------- Next volunteer planting day ----------
let EVENT; // undefined = loading, null = none scheduled
const eventCard = document.getElementById("eventCard");
const eventForm = document.getElementById("eventForm");
const eventMsg = document.getElementById("eventMsg");
const eventBtn = document.getElementById("eventBtn");

// Google Calendar wants UTC times like 20261211T060000Z.
const gcalTime = (iso) => new Date(iso).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");

function renderEvent() {
  if (EVENT === undefined) return;
  const E = ui().ev;
  if (!EVENT) {
    eventCard.innerHTML = `<p>${esc(E.none)}</p>`;
    eventForm.hidden = true;
    return;
  }
  const e = EVENT;
  const start = new Date(e.start), end = new Date(e.end);
  const tz = { timeZone: "Africa/Cairo" };
  const dateStr = start.toLocaleDateString(locale(), { ...tz, weekday: "long", day: "numeric", month: "long", year: "numeric" });
  const timeFmt = { ...tz, hour: "numeric", minute: "2-digit" };
  const timeStr = `${start.toLocaleTimeString(locale(), timeFmt)} – ${end.toLocaleTimeString(locale(), timeFmt)}`;
  const cairoDay = (d) => new Date(d.toLocaleDateString("en-CA", tz));
  const days = Math.max(0, Math.round((cairoDay(start) - cairoDay(new Date())) / 86400000));
  const pct = Math.round((1 - e.spots_left / e.capacity) * 100);
  const cal = "https://calendar.google.com/calendar/render?" + new URLSearchParams({
    action: "TEMPLATE", text: e.title[lang], dates: `${gcalTime(e.start)}/${gcalTime(e.end)}`,
    location: e.place[lang], details: e.meeting[lang],
  });
  const mapUrl = `https://www.google.com/maps/search/?api=1&query=${e.lat},${e.lng}`;

  eventCard.innerHTML = `
    <div class="event-date">
      <span class="event-countdown">${esc(E.inDays(days).replace(/\d+/, fmtNum(days)))}</span>
      <h3>${esc(e.title[lang])}</h3>
    </div>
    <dl class="event-facts">
      <div><dt>🗓️ ${E.when}</dt><dd>${esc(dateStr)}<br>${esc(timeStr)}</dd></div>
      <div><dt>📍 ${E.where}</dt><dd>${esc(e.place[lang])}<br><small>${esc(e.meeting[lang])}</small></dd></div>
      <div><dt>🌳 ${E.trees}</dt><dd>${esc(E.treesN(fmtNum(e.trees)))}</dd></div>
    </dl>
    <div class="spots">
      <div class="bar"><i style="width:${pct}%"></i></div>
      <p>${e.spots_left > 0 ? esc(E.spots(fmtNum(e.spots_left), fmtNum(e.capacity))) : `<strong>${esc(E.full)}</strong>`}</p>
    </div>
    <p class="bring-title">${E.bring}</p>
    <ul class="bring">${e.bring[lang].map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
    <div class="event-links">
      <a href="${esc(cal)}" target="_blank" rel="noopener">${E.calendar}</a>
      <a href="${esc(mapUrl)}" target="_blank" rel="noopener">${E.map}</a>
    </div>`;
  eventForm.hidden = false;
  eventBtn.disabled = e.spots_left <= 0;
}

fetch("/api/events/next")
  .then((r) => (r.ok ? r.json() : null))
  .catch(() => null)
  .then((e) => { EVENT = e; renderEvent(); });

eventForm.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  if (!EVENT) return;
  const E = ui().ev;
  const f = eventForm.elements;
  const name = f.name.value.trim();
  const phone = normalizeDigits(f.phone.value);
  f.name.classList.toggle("invalid", !name);
  f.phone.classList.toggle("invalid", !EG_MOBILE.test(phone));
  const fail = (key) => { eventMsg.textContent = E.errors[key] || E.errors.generic; eventMsg.classList.add("error"); };
  if (!name) return fail("name");
  if (!EG_MOBILE.test(phone)) return fail("phone");

  eventBtn.disabled = true;
  eventBtn.textContent = E.sending;
  eventMsg.textContent = "";
  try {
    const res = await fetch(`/api/events/${encodeURIComponent(EVENT.id)}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, phone, people: Number(f.people.value) }),
    });
    const data = await res.json().catch(() => ({}));
    if (data.spots_left !== undefined) { EVENT = { ...EVENT, spots_left: data.spots_left }; }
    if (!res.ok) { renderEvent(); return fail(data.error); }
    renderEvent();
    eventMsg.classList.remove("error");
    eventMsg.textContent = E.ok(name, fmtNum(Number(f.people.value)));
    eventForm.reset();
  } catch {
    fail("generic");
  } finally {
    eventBtn.textContent = t("ev.submit");
    eventBtn.disabled = !EVENT || EVENT.spots_left <= 0;
  }
});

// ---------- Join form ----------
// Accept Arabic-Indic digits, spaces and dashes; Egyptian mobiles are 01[0125] + 8 digits.
const normalizeDigits = (s) => s.replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(/[\s-]/g, "");
const EG_MOBILE = /^(?:\+20|0020|0)?1[0125]\d{8}$/;

document.getElementById("volForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const form = e.target;
  const msg = document.getElementById("volMsg");
  const name = form.elements.name.value.trim();
  const phone = normalizeDigits(form.elements.phone.value);
  const emailInput = form.elements.email;

  const nameOk = !!name;
  const phoneOk = EG_MOBILE.test(phone);
  const emailOk = !emailInput.value.trim() || emailInput.checkValidity();
  form.elements.name.classList.toggle("invalid", !nameOk);
  form.elements.phone.classList.toggle("invalid", !phoneOk);
  emailInput.classList.toggle("invalid", !emailOk);

  if (!nameOk || !phoneOk || !emailOk) {
    msg.textContent = !nameOk || !phoneOk ? ui().volMissing : ui().volBadEmail;
    msg.classList.add("error");
    return;
  }
  const hoodSel = form.elements.hood;
  const hoodName = hoodSel.options[hoodSel.selectedIndex].text;
  const street = form.elements.street.value.trim();
  msg.classList.remove("error");
  msg.textContent = ui().volOk(name, street ? `${street}${lang === "ar" ? "، " : ", "}${hoodName}` : hoodName);
  form.reset();
});

// ---------- Init ----------
document.getElementById("year").textContent = new Date().getFullYear();
applyLang();
if (new URLSearchParams(location.search).has("canceled")) {
  showSponsorMsg(ui().canceled, true);
  openCart();
  history.replaceState(null, "", location.pathname + location.hash);
}
