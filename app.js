// Static cart: localStorage only, no server. Relative paths so it works on
// GitHub Pages under the repo subfolder.
const KEY = "northline-cart";

function read() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || "[]");
    return Array.isArray(raw) ? raw : [];
  } catch {
    return [];
  }
}

function write(lines) {
  try {
    localStorage.setItem(KEY, JSON.stringify(lines));
  } catch {}
  paint();
}

function add(slug, qty = 1) {
  const lines = read();
  const hit = lines.find((l) => l.slug === slug);
  if (hit) hit.qty += qty;
  else lines.push({ slug, qty });
  write(lines);
}

function paint() {
  const count = document.getElementById("cart-count");
  if (count) count.textContent = "(" + read().reduce((n, l) => n + l.qty, 0) + ")";

  const box = document.getElementById("cart-lines");
  if (!box) return;
  const catalog = window.CATALOG || {};
  const lines = read();
  if (lines.length === 0) {
    box.innerHTML = '<p class="muted">Cart is empty. <a href="shop.html">Browse the shop</a>.</p>';
    return;
  }
  let total = 0;
  const rows = lines.map((l) => {
    const p = catalog[l.slug];
    if (!p) return "";
    total += p.price * l.qty;
    return (
      '<tr><td><a href="product/' + p.slug + '.html">' + p.name + '</a>' +
      '<p class="muted">$' + p.price.toFixed(2) + "</p></td>" +
      "<td style=\"text-align:right\"><span class=\"price\">$" + (p.price * l.qty).toFixed(2) +
      '</span> <button data-slug="' + p.slug + '" data-qty="0">remove</button></td></tr>'
    );
  });
  box.innerHTML = "<table>" + rows.join("") + "</table>" +
    '<p class="price">Subtotal <span class="accent">$' + total.toFixed(2) + "</span> " +
    '<span class="muted">— shipping and tax at checkout</span></p>';
  box.querySelectorAll("button[data-slug]").forEach((b) => {
    b.onclick = () => {
      const lines = read();
      write(lines.filter((l) => l.slug !== b.dataset.slug));
    };
  });
}

document.querySelectorAll("button.add").forEach((b) => {
  b.onclick = () => {
    add(b.dataset.slug);
    b.textContent = "added";
  };
});

paint();
