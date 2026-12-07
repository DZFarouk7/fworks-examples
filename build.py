#!/usr/bin/env python3
"""Static generator for the fworks example store.

Edit data/products.json (or this template), run:  python build.py
Output goes to docs/ - that is what GitHub Pages serves (Pages accepts / or /docs).
No server, no database: every page here is plain HTML written from the JSON.
Paths are relative so the site works under https://<user>.github.io/<repo>/
"""
import json
import html
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(ROOT, "data", "products.json"), encoding="utf-8"))
DIST = os.path.join(ROOT, "docs")
CSS = open(os.path.join(ROOT, "style.css"), encoding="utf-8").read()
STORE = html.escape(DATA["store"])
TAGLINE = html.escape(DATA["tagline"])
PRODUCTS = DATA["products"]



# Pattern keys the portfolio already has (data/projects.ts). If you add a new
# key here it must also exist there, otherwise the card falls back to novaShop.
CAT_PATTERN = {
    "Outerwear": "novaShop",
    "Knitwear": "speedRun",
    "Accessories": "autoPipe",
    "Footwear": "audit",
}

def pages_json():
    items = [{"file": "index.html", "label": STORE + " - home", "pattern": "portfolioGrid"}]
    items.append({"file": "shop.html", "label": STORE + " - shop", "pattern": "autoPipe"})
    for pr in PRODUCTS:
        items.append({
            "file": "product/" + pr["slug"] + ".html",
            "label": pr["name"],
            "pattern": CAT_PATTERN.get(pr["category"], "redline"),
        })
    items.append({"file": "cart.html", "label": STORE + " - cart", "pattern": "redline"})
    items.append({"file": "checkout.html", "label": STORE + " - checkout", "pattern": "audit"})
    items.append({"file": "about.html", "label": STORE + " - about", "pattern": "novaShop"})
    return items

def esc(s):
    return html.escape(str(s))


def money(n):
    return "$%.2f" % float(n)


def page(title, body):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
{CSS}
</style>
</head>
<body>
<header class="top">
  <a class="brand" href="index.html">{STORE}</a>
  <nav>
    <a href="shop.html">Shop</a>
    <a href="about.html">About</a>
  </nav>
  <a class="cart-link" href="cart.html">Cart <span id="cart-count"></span></a>
</header>
<main>
{body}
</main>
<footer class="foot">
  <span class="accent">{STORE}</span> - static example site, no backend
  <a href="https://fworks.dev" class="back">back to fworks.dev</a>
</footer>
<script src="app.js"></script>
</body>
</html>
"""


def card(p, show_stock=False):
    stock = f' <span class="muted">{esc(p["stock"])} in stock</span>' if show_stock else ""
    return f"""<a class="card" href="product/{esc(p['slug'])}.html">
  <div class="swatch" style="background:{esc(p['swatch'])}"></div>
  <div class="pad">
    <p class="muted">{esc(p['category'])}</p>
    <h2 style="margin:4px 0 6px">{esc(p['name'])}</h2>
    <p class="muted">{esc(p['blurb'])}</p>
    <p class="price">{money(p['price'])}{stock}</p>
  </div>
</a>"""


def write(name, content):
    out = os.path.join(DIST, name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(content)
    print("wrote", os.path.relpath(out, ROOT))


# home
cats = sorted({p["category"] for p in PRODUCTS})
cat_links = "".join(
    f'<a class="card" style="display:block;padding:14px" href="shop.html">{esc(c)} '
    f'<span class="muted">{len([p for p in PRODUCTS if p["category"] == c])}</span></a>'
    for c in cats
)
write("index.html", page(f"{STORE} — static example store", f"""
<p class="kicker">static example site - no server calls</p>
<h1>{STORE}<span class="sub" style="display:block">{TAGLINE}</span></h1>
<div class="grid" style="margin-top:18px">{cat_links}</div>
<h2>Featured</h2>
<div class="grid">{''.join(card(p) for p in PRODUCTS[:3])}</div>
<p style="margin-top:22px" class="price"><a href="shop.html">shop all {len(PRODUCTS)} items</a>
<span class="muted"> - every page is generated from data/products.json</span></p>
"""))

# shop
sections = "".join(
    f'<h2 id="{esc(c)}" class="accent">{esc(c)}</h2><div class="grid">' +
    "".join(card(p, show_stock=True) for p in PRODUCTS if p["category"] == c) + "</div>"
    for c in cats
)
write("shop.html", page(f"Shop — {STORE}", f"""
<h1>{STORE} — all items</h1>
<p class="muted">{len(PRODUCTS)} products · static catalogue, no API</p>
{sections}
"""))

# product pages
for p in PRODUCTS:
    related = "".join(
        f'<a class="card" style="display:block;padding:14px" href="product/{esc(r["slug"])}.html">'
        f'<span>{esc(r["name"])}</span> <span class="muted price">{money(r["price"])}</span></a>'
        for r in PRODUCTS
        if r["category"] == p["category"] and r["slug"] != p["slug"]
    )
    write(f"product/{p['slug']}.html", page(f"{p['name']} — {STORE}", f"""
<p class="crumbs"><a href="shop.html">shop</a> / {esc(p['category'])}</p>
<div class="two" style="margin-top:16px">
  <div class="swatch" style="height:240px;background:{esc(p['swatch'])}"></div>
  <div>
    <h1>{esc(p['name'])}</h1>
    <p class="price accent">{money(p['price'])}</p>
    <p class="muted">{esc(p['stock'])} in stock</p>
    <p>{esc(p['detail'])}</p>
    <button class="add" data-slug="{esc(p['slug'])}">Add to cart</button>
  </div>
</div>
{'<h2>Same category</h2><div class="grid">' + related + '</div>' if related else ''}
"""))

# cart
write("cart.html", page(f"Cart — {STORE}", """
<h1>Cart</h1>
<p class="muted">client-side only - stored in your browser, nothing sent to a server</p>
<div id="cart-lines" style="margin-top:18px"></div>
<p style="margin-top:18px" class="price"><a href="checkout.html">go to checkout</a></p>
"""))

# checkout
write("checkout.html", page(f"Checkout — {STORE}", """
<h1>Checkout</h1>
<p class="muted">demo form - nothing is submitted anywhere, no payment processing</p>
<div class="two" style="margin-top:18px">
  <form onsubmit="return false">
    <input required placeholder="Full name">
    <input required type="email" placeholder="Email">
    <input required placeholder="Address">
    <select>
      <option>Standard shipping — $7.00</option>
      <option>Express shipping — $16.00</option>
      <option>Pickup — free</option>
    </select>
    <button>Place order (demo)</button>
  </form>
  <div>
    <h2>Your items</h2>
    <div id="cart-lines"></div>
    <p class="muted"><a href="cart.html">back to cart</a></p>
  </div>
</div>
"""))

# about
write("about.html", page(f"About — {STORE}", f"""
<h1>About {STORE}</h1>
<p class="sub" style="max-width:520px">
Static example storefront - the kind of site I build. Every page here is plain HTML
generated from one data file: no database, no API, no server functions. The cart lives
in your browser only. Swap the data file for real content, or wire it to a store backend,
and the same layout runs as a live shop.
</p>
<h2>What is in this build</h2>
<ul class="notes">
  <li>* static pages: home, shop, {len(PRODUCTS)} product pages, cart, checkout, about</li>
  <li>* generated by build.py from data/products.json - edit the JSON, rebuild, push</li>
  <li>* client-side cart with localStorage - no backend required</li>
  <li>* black / red / white theme</li>
  <li>* works on GitHub Pages as a repo, embedded as a frame on fworks.dev</li>
</ul>
<p class="price"><a href="index.html">home</a> · <a href="shop.html">shop</a> · <a href="cart.html">cart</a> · <a href="checkout.html">checkout</a></p>
"""))

# the card list the portfolio reads at request time
import json as _json
write("pages.json", _json.dumps(pages_json(), indent=2) + "\n")

# assets
for f in ["style.css", "app.js"]:
    src = open(os.path.join(ROOT, f), encoding="utf-8").read()
    write(f, src)

print(f"\n{len(os.listdir(DIST))} entries in dist/, {len(PRODUCTS)} product pages")
