// Anatomy for Radiotherapy: Cloudflare Worker in front of the static site in ./site
//
// Access code gate
//   The site is private for now. Visitors enter the access code on the sign-in page.
//   The code itself is not stored here, only its SHA-256 hash. The hash is no longer in site/site.js:
//   the sign-in page asks this worker (/__login) and never checks the code itself.
//   To change the code: put the new hash in CODE_HASH below.
//
//   Stronger option (recommended): add a secret called ACCESS_CODE to this Worker in Cloudflare
//   (Workers & Pages > rtanatomy > Settings > Variables and Secrets > Add > type Secret).
//   From then on only that code works (capitals or small letters, both accepted), CODE_HASH is ignored,
//   and the browser is given a signed token, not the code. Nothing in the repo holds the code.
//   To open the site to everyone: set GATE to false here and NO_CODE to true in site/site.js.
// A visitor enters the code once per browser; it is remembered for 30 days.

const GATE = true;
const CODE_HASH = "19ce7dd000ff34d21f3246b3b4e6e639491751bb1e1fc3f7ea657703d98be9d7";
const COOKIE = "rtv_gate";
const MAX_AGE = 60 * 60 * 24 * 30;

// what the sign-in page itself needs, served without a code
const OPEN = new Set(["/", "/index.html", "/site.css", "/site.js", "/favicon.ico", "/robots.txt"]);

const HEADERS = {
  "X-Frame-Options": "DENY",
  "Referrer-Policy": "strict-origin-when-cross-origin",
  "X-Content-Type-Options": "nosniff",
  "X-Robots-Tag": "noindex, nofollow",
  "Strict-Transport-Security": "max-age=31536000",
  "Content-Security-Policy": "frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'",
  "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
};

async function sha(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).map((x) => x.toString(16).padStart(2, "0")).join("");
}

function cookie(req, name) {
  for (const part of (req.headers.get("cookie") || "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return decodeURIComponent(v.join("="));
  }
  return null;
}

function out(res, extra) {
  const r = new Response(res.body, res);
  for (const [k, v] of Object.entries(HEADERS)) r.headers.set(k, v);
  for (const [k, v] of Object.entries(extra || {})) r.headers.set(k, v);
  return r;
}

const json = (obj, status, extra) => out(new Response(JSON.stringify(obj), { status, headers: { "content-type": "application/json" } }), { "Cache-Control": "no-store", ...(extra || {}) });

const norm = (s) => s.trim().toUpperCase();
const secretOf = (env) => (env && typeof env.ACCESS_CODE === "string" && env.ACCESS_CODE.trim() ? norm(env.ACCESS_CODE) : null);

// is this the right access code? (the Cloudflare secret if there is one, otherwise CODE_HASH)
async function codeOk(code, env) {
  if (typeof code !== "string" || code.length === 0 || code.length > 64) return false;
  const s = secretOf(env);
  if (s) return (await sha("rtv-code|" + norm(code))) === (await sha("rtv-code|" + s));
  return (await sha(norm(code))) === CODE_HASH;
}

// what the browser keeps after signing in: with a secret, a token signed with it; without, the code (as before)
async function token(env) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secretOf(env)), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode("rtv-gate-v2"));
  return Array.from(new Uint8Array(sig)).map((x) => x.toString(16).padStart(2, "0")).join("");
}
async function cookieOk(value, env) {
  if (typeof value !== "string" || !value) return false;
  if (secretOf(env)) return value === (await token(env));
  return codeOk(value, env);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname;

    if (path === "/__login") {
      if (req.method !== "POST") return json({ ok: false }, 405);
      let code = "";
      try { code = (await req.json()).code; } catch (e) {}
      if (!(await codeOk(code, env))) return json({ ok: false }, 401);
      const keep = secretOf(env) ? await token(env) : norm(code);
      return json({ ok: true }, 200, { "Set-Cookie": `${COOKIE}=${encodeURIComponent(keep)}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax` });
    }
    if (path === "/__logout") {
      return json({ ok: true }, 200, { "Set-Cookie": `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` });
    }

    if (GATE && !OPEN.has(path) && !(await cookieOk(cookie(req, COOKIE), env))) {
      const wantsPage = req.method === "GET" && (req.headers.get("accept") || "").includes("text/html");
      if (wantsPage) return out(new Response(null, { status: 302, headers: { Location: "/" } }), { "Cache-Control": "no-store" });
      return json({ error: "sign in first" }, 401);
    }

    // "/" is the sign-in page
    const target = path === "/" ? new Request(new URL("/index.html", url), req) : req;
    const res = await env.ASSETS.fetch(target);
    // pages and data are private while the gate is on: keep them out of shared caches
    return out(res, { "Cache-Control": GATE ? "private, max-age=300" : "public, max-age=300" });
  },
};
