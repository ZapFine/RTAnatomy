# RT Anatomy security review

Weekly review by Claude (security reviewer). Newest review first. This file is not part of the website (only `site/` is served).

## Changes of 25 December 2026 (Omar asked, live, for the gate to be hardened with the same code)

Done:
1. Fix 12: `Strict-Transport-Security`, a basic `Content-Security-Policy` (no framing, no plugins, forms and base URL to this site only) and `Permissions-Policy` added to the worker's headers. Scripts are not restricted, so the viewer is unchanged.
2. Fix 11, step 1: the code's hash is no longer in `site/site.js`. The sign-in page relies only on the worker's answer from `/__login`; if the worker cannot be reached it says so and does not sign in. `rtv-auth` in the browser is now just a "signed in here" marker (`1`); the worker still checks the real code on every request. People already signed in stay signed in. Tools that read the hash (`tools/check.py` and six others) now set the marker instead.
3. Tested: worker logic run in Node (sign-in page, wrong code, page and data without a cookie, bad cookie: all as before, all with the new headers); sign-in page tried with the server answering yes, no and not at all; `tools/check.py` passed.

Not done, and why:
- The cookie still holds the code. Replacing it with a token needs either the code or a server secret, and I have neither. It comes with the new-code step below.

**New finding, more important than R1: the GitHub repository `ZapFine/rtanatomy` is public** (GitHub reports `visibility: public`). That means:
- anyone can read or download the whole site, scans, lessons and questions from GitHub without the access code, so the gate only protects the Cloudflare address;
- `CODE_HASH` is readable in `cloudflare/worker.js`, and the old hash stays in the git history even if removed, so the present code can still be worked out offline.

Added later the same day (Omar said to go on): the worker is ready for a long code held as a Cloudflare secret. Nothing changes until the secret exists. Tested in Node with and without the secret (15 checks, all passed).

To switch to a new code (about two minutes, no code change needed):
1. Choose four or five random words joined by hyphens. Do not put the code in the repo, in a chat with an agent, or in any file here.
2. Cloudflare dashboard > Workers & Pages > `rtanatomy` > Settings > Variables and Secrets > Add. Type: Secret. Name: `ACCESS_CODE`. Value: the new code. Save and deploy.
3. From then on only the new code works, in capitals or small letters. Everyone signs in once more. The browser keeps a signed token, not the code. `CODE_HASH` is ignored.
4. To go back, delete the secret.
5. Optional: add a rate-limiting rule for `/__login` in Cloudflare (Security > WAF > Rate limiting rules), for example 10 requests a minute per IP address.

Needs Omar (in this order):
1. Decide whether the repository should be private. If yes: GitHub > the repository > Settings > General > Danger Zone > Change visibility > Private. Check afterwards that the Cloudflare deploy still runs.
2. Then change the access code to a long one held as a Cloudflare secret (Fix 11, steps 2 to 4). The present code must be treated as known. Ask Claude to prepare the worker change; you add the secret in Cloudflare.
3. If the site is meant to be open anyway (it is free, openly licensed teaching material), the simpler honest choice is to leave the repository public and accept that the code is a "not yet launched" curtain only.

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
