// Anatomy for Radiotherapy: Cloudflare Worker in front of the static site in ./site
//
// Access code gate
//   The site is private for now. Visitors enter the access code on the sign-in page.
//   The code itself is not stored here, only its SHA-256 hash. The hash is no longer in site/site.js:
//   the sign-in page asks this worker (/__login) and never checks the code itself.
//   To change the code: put the new hash in CODE_HASH below.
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

async function codeOk(code) {
  return typeof code === "string" && code.length > 0 && code.length <= 64 && (await sha(code.trim().toUpperCase())) === CODE_HASH;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const path = url.pathname;

    if (path === "/__login") {
      if (req.method !== "POST") return json({ ok: false }, 405);
      let code = "";
      try { code = (await req.json()).code; } catch (e) {}
      if (!(await codeOk(code))) return json({ ok: false }, 401);
      return json({ ok: true }, 200, { "Set-Cookie": `${COOKIE}=${encodeURIComponent(code.trim().toUpperCase())}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax` });
    }
    if (path === "/__logout") {
      return json({ ok: true }, 200, { "Set-Cookie": `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` });
    }

    if (GATE && !OPEN.has(path) && !(await codeOk(cookie(req, COOKIE)))) {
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
