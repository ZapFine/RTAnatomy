# RT Anatomy security review

Weekly review by Claude (security reviewer). Newest review first. This file is not part of the website (only `site/` is served).

## Review of 20 December 2026 (first review)

### Summary
1. RT Anatomy has no accounts, payments or database. The main risks are the access-code gate and patient privacy in the scans.
2. The gate works on the server: without the right code, pages, scans and data are refused. Its weak point is that the code's hash is public and the code is short (8 characters in the form XXXX-XXXX), so a determined person could work it out offline in minutes to hours. See Fix 11.
3. No secrets, emails or personal data are in the repo or its history. The 52 scan and outline files carry no hidden header text or attached DICOM data.
4. One open privacy question is already in `REVIEW.md`: a head scan whose face the provider did not remove (an agent blanked the face below the eyes). Please answer it before publishing.
5. The security headers are good. HSTS and a Content-Security-Policy would add a little more (Fix 12). I did not change the worker myself, because the project rules forbid touching it.

### Findings (most serious first)

| # | Rank | What | Status |
|---|------|------|--------|
| R1 | Important | Short access code with a public, unsalted hash: can be worked out offline | Needs Omar: **Fix 11** |
| R2 | Minor | No limit on wrong-code attempts at `/__login` | Needs Omar: part of Fix 11 |
| R3 | Minor | No HSTS or Content-Security-Policy header | Needs Omar: **Fix 12** |
| R4 | Privacy | Head scan with the face blanked by an agent, not the provider | Already in REVIEW.md; needs Omar |

#### R1 Important: how strong the access code really is
- Where: the SHA-256 of the code is in `site/site.js` (`SITE.hash`), which anyone can download from the sign-in page, and in `cloudflare/worker.js`. The code is 8 characters (XXXX-XXXX). The hash has no secret salt and SHA-256 is very fast to compute.
- What that means: someone can test billions of guesses a second on an ordinary graphics card without touching your site. An 8-character code of capital letters and digits falls in roughly minutes to a few hours. Letters only is quicker. (I did not try; this is arithmetic.) Note also that anyone who has the code can share it.
- How much it matters: the content is openly licensed teaching material, so the gate is a "not yet published" curtain, not a vault. If that is all you want, this is acceptable. If you want it to really keep people out until launch, Fix 11.
- Fix 11 (changes the gate and the code, so your approval is needed):
  1. Remove `hash` from `site/site.js` and let the sign-in page rely only on the server's answer from `/__login` (it already does when the server answers).
  2. Use a long code: four or five random words (for example `maple-orbit-tunnel-velvet`). Store it as a Cloudflare Worker secret (`ACCESS_CODE`), not in the repo.
  3. In the worker, compare the code to the secret, and set the cookie to an HMAC of a fixed text keyed with the secret, not to the code itself.
  4. Add a Cloudflare rate-limiting rule on `/__login` (for example 10 tries a minute per IP address) in the dashboard.
  - Could break: everyone has to enter the new code once. Nothing else changes.

#### R3 Minor: extra headers
- Fix 12: add these to `HEADERS` in `cloudflare/worker.js`:
```js
  "Strict-Transport-Security": "max-age=31536000",
  "Content-Security-Policy": "frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
```
  These don't restrict scripts, so the viewer keeps working. A full script policy would need more testing.

### Checked and fine
- **The gate is enforced by the worker.** Every path except the sign-in page, `site.css`, `site.js`, the favicon and `robots.txt` needs a valid cookie. Pages redirect to sign-in, and data and scan files return 401. The cookie is `HttpOnly`, `Secure` and `SameSite=Lax`. Pages carry `Cache-Control: private` while the gate is on.
- **Headers:** `X-Frame-Options: DENY`, `nosniff`, `strict-origin-when-cross-origin` and `noindex, nofollow`.
- **Repo:** no secrets (keys, tokens, private keys) in the files or git history. No `.env` files. No email addresses or other personal data outside credits.
- **Scans:** 52 image and outline files decoded. The NIfTI description and aux fields are empty, and no files carry header extensions (where DICOM tags could hide). All data comes from openly licensed collections, as recorded in `cases.json`.

### Could not check
- The live site and its response headers: this environment cannot reach it. I reviewed the code instead.
- Accounts (questions for Omar): is two-factor authentication on for GitHub and Cloudflare? Who else can deploy or change the Cloudflare worker?
