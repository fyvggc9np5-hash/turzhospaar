let token = localStorage.getItem("token");
let currentUser = null;
const PAGE_SIZE = 4;
let page = 0;

function $(id) {
  return document.getElementById(id);
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function api(path, options = {}) {
  const headers = options.headers || {};
  if (token) headers["Authorization"] = "Bearer " + token;
  if (typeof options.body === "string") headers["Content-Type"] = "application/json";
  const res = await fetch(path, { ...options, headers });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    let msg = "Қате орындалды";
    if (res.status === 401 && !path.startsWith("/auth/login")) msg = "Алдымен жүйеге кіріңіз";
    else if (data && typeof data.detail === "string") msg = data.detail;
    else if (data && Array.isArray(data.detail)) {
      msg = data.detail.map((e) => e.loc.slice(1).join(".") + ": " + e.msg).join("; ");
    }
    throw new Error(msg);
  }
  return data;
}

function showView(name) {
  document.querySelectorAll(".view").forEach((v) => v.classList.add("hidden"));
  $("view-" + name).classList.remove("hidden");
  if (name === "catalog") loadTours();
  if (name === "cart") loadCart();
  if (name === "orders") loadOrders();
  if (name === "admin") loadAdminList();
}

/* ---------- Каталог ---------- */
function tourCard(t) {
  const img = t.image_url ? `<img src="${esc(t.image_url)}" alt="">` : `<div class="no-img">Сурет жоқ</div>`;
  return `<div class="card">${img}<h3>${esc(t.title)}</h3>
    <p>${esc(t.country)} · ${t.days} күн</p><p class="price">${t.price} ₸</p>
    <button onclick="showTour(${t.id})">Толығырақ</button>
    <button onclick="addToCart(${t.id})">Себетке</button></div>`;
}

async function loadTours() {
  const p = new URLSearchParams();
  if ($("f-search").value) p.set("search", $("f-search").value);
  if ($("f-direction").value) p.set("direction", $("f-direction").value);
  if ($("f-min").value) p.set("min_price", $("f-min").value);
  if ($("f-max").value) p.set("max_price", $("f-max").value);
  p.set("skip", page * PAGE_SIZE);
  p.set("limit", PAGE_SIZE);
  try {
    const tours = await api("/tours/?" + p.toString());
    $("tour-list").innerHTML = tours.map(tourCard).join("") || "<p>Тур табылмады</p>";
    $("page-no").textContent = page + 1;
    $("next-btn").disabled = tours.length < PAGE_SIZE;
    $("prev-btn").disabled = page === 0;
  } catch (e) {
    $("tour-list").innerHTML = "<p>" + esc(e.message) + "</p>";
  }
}

function searchTours() {
  page = 0;
  loadTours();
}

function changePage(step) {
  page = Math.max(0, page + step);
  loadTours();
}

async function showTour(id) {
  const t = await api("/tours/" + id);
  $("tour-detail").innerHTML = `<h3>${esc(t.title)}</h3><p>${esc(t.description)}</p>
    <p>Ел: ${esc(t.country)}. Ұзақтығы: ${t.days} күн.</p><p class="price">${t.price} ₸</p>`;
}

/* ---------- Тіркелу және кіру ---------- */
async function registerUser() {
  try {
    await api("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email: $("reg-email").value, full_name: $("reg-name").value, password: $("reg-password").value }),
    });
    $("reg-msg").textContent = "Тіркелу сәтті өтті. Енді жүйеге кіріңіз.";
  } catch (e) {
    $("reg-msg").textContent = e.message;
  }
}

async function login() {
  const form = new URLSearchParams();
  form.set("username", $("login-email").value);
  form.set("password", $("login-password").value);
  try {
    const data = await api("/auth/login", { method: "POST", body: form });
    token = data.access_token;
    localStorage.setItem("token", token);
    await loadUser();
    showView("catalog");
  } catch (e) {
    $("login-msg").textContent = e.message;
  }
}

async function loadUser() {
  try {
    currentUser = await api("/auth/me");
  } catch (e) {
    currentUser = null;
  }
  const logged = currentUser !== null;
  $("nav-login").classList.toggle("hidden", logged);
  $("nav-register").classList.toggle("hidden", logged);
  $("nav-logout").classList.toggle("hidden", !logged);
  $("nav-admin").classList.toggle("hidden", !(logged && currentUser.role === "admin"));
}

function logout() {
  token = null;
  localStorage.removeItem("token");
  currentUser = null;
  loadUser();
  showView("home");
}

/* ---------- Себет және тапсырыс ---------- */
async function addToCart(id) {
  try {
    await api("/cart/", { method: "POST", body: JSON.stringify({ tour_id: id, quantity: 1 }) });
    alert("Тур себетке қосылды");
  } catch (e) {
    alert(e.message);
  }
}

async function loadCart() {
  try {
    const items = await api("/cart/");
    let total = 0;
    $("cart-list").innerHTML =
      items
        .map((i) => {
          total += i.tour.price * i.quantity;
          return `<div class="row"><span>${esc(i.tour.title)} × ${i.quantity}</span>
            <span>${i.tour.price * i.quantity} ₸</span>
            <button onclick="removeFromCart(${i.id})">Жою</button></div>`;
        })
        .join("") || "<p>Себет бос</p>";
    $("cart-total").textContent = total;
  } catch (e) {
    $("cart-list").innerHTML = "<p>" + esc(e.message) + "</p>";
  }
}

async function removeFromCart(id) {
  await api("/cart/" + id, { method: "DELETE" });
  loadCart();
}

async function makeOrder() {
  try {
    const order = await api("/orders/", { method: "POST" });
    $("cart-msg").textContent = "Тапсырыс №" + order.id + " рәсімделді";
    loadCart();
  } catch (e) {
    $("cart-msg").textContent = e.message;
  }
}

async function loadOrders() {
  $("user-info").textContent = currentUser ? currentUser.full_name + " (" + currentUser.email + ")" : "";
  try {
    const orders = await api("/orders/");
    $("order-list").innerHTML =
      orders
        .map((o) => `<div class="row"><span>Тапсырыс №${o.id}, ${new Date(o.created_at).toLocaleDateString()}</span><span>${o.total} ₸</span></div>`)
        .join("") || "<p>Тапсырыстар жоқ</p>";
  } catch (e) {
    $("order-list").innerHTML = "<p>" + esc(e.message) + "</p>";
  }
}

/* ---------- Әкімші панелі ---------- */
async function loadAdminList() {
  const tours = await api("/tours/?limit=50");
  $("admin-list").innerHTML = tours
    .map((t) => `<div class="row"><span>${esc(t.title)}</span>
      <span><button onclick="editTour(${t.id})">Өзгерту</button>
      <button onclick="deleteTour(${t.id})">Жою</button></span></div>`)
    .join("");
}

async function editTour(id) {
  const t = await api("/tours/" + id);
  $("a-id").value = t.id;
  $("a-title").value = t.title;
  $("a-description").value = t.description;
  $("a-price").value = t.price;
  $("a-country").value = t.country;
  $("a-direction").value = t.direction;
  $("a-days").value = t.days;
  $("a-image").value = t.image_url || "";
}

async function saveTour() {
  const id = $("a-id").value;
  const body = JSON.stringify({
    title: $("a-title").value,
    description: $("a-description").value,
    price: Number($("a-price").value),
    country: $("a-country").value,
    direction: $("a-direction").value,
    days: Number($("a-days").value || 1),
    image_url: $("a-image").value || null,
  });
  try {
    await api(id ? "/tours/" + id : "/tours/", { method: id ? "PUT" : "POST", body });
    $("admin-msg").textContent = "Сақталды";
    $("a-id").value = "";
    loadAdminList();
  } catch (e) {
    $("admin-msg").textContent = e.message;
  }
}

async function deleteTour(id) {
  if (!confirm("Турды жою керек пе?")) return;
  await api("/tours/" + id, { method: "DELETE" });
  loadAdminList();
}

loadUser();
