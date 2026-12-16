# Anatomy for Radiotherapy (RT Anatomy)

A free teaching site for anatomy on radiotherapy imaging: CT, MRI and PET-CT cases with outlined structures, guided lessons, MCQs and a contouring practice mode.

- `site/` is the whole website (plain HTML, CSS and JavaScript, no build step). The scans are the large `*_part00.txt` files.
- `cloudflare/worker.js` puts an access code in front of the site while it is private.
- `wrangler.jsonc` is the Cloudflare setup. Deploy command: `npx wrangler deploy`.

Not for clinical use. Outlines are teaching approximations. Scans are open-licence research data; credits are on the About page and inside each case.
