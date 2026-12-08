# website

Static site built with Vite. `npm ci && npm run build` writes dist/; `npm run check` compares every field in dist/data.json with claims.json and results/. `npm run preview` serves on 127.0.0.1. Set SITE_BASE to the hosting path before building (default ./).

`python3 tools/check_export.py <exported case json>` checks an exported case against dist/data.json.
