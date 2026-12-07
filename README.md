# fworks-examples

Static example storefront (NORTHLINE) — plain HTML, no backend, no database, no API.

**To change the examples:** edit `data/products.json`, run `python3 build.py`, commit, push.
GitHub Pages serves `docs/`.

- 8 product pages + home, shop, cart, checkout, about — all generated
- cart is client-side `localStorage` only
- relative asset paths, so it works under `https://<user>.github.io/fworks-examples/`
- fworks.dev shows this site as an iframe frame on the `/page` route (admin Settings → `examples_url`)
