// Shared site settings and helpers
const SITE = { name: 'Anatomy for Radiotherapy', short: 'RT Anatomy' };
const MARK = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#ffb703"/><circle cx="16" cy="16" r="8.5" fill="none" stroke="#16120a" stroke-width="2.4"/><circle cx="16" cy="16" r="3.2" fill="#16120a"/><path d="M16 3.5v5M16 23.5v5M3.5 16h5M23.5 16h5" stroke="#16120a" stroke-width="2.4" stroke-linecap="round"/></svg>';
// access code: set NO_CODE to true to switch it off (the Cloudflare worker has its own GATE switch too)
const NO_CODE = false;
// 'rtv-auth' only remembers that this browser has signed in, so pages can skip the sign-in screen; the server checks the real code on every request
function authed() { if (NO_CODE) return true; try { return !!localStorage.getItem('rtv-auth'); } catch (e) { return false; } }
function guard() { if (!authed()) location.replace('index.html'); }
function signOut() { try { localStorage.removeItem('rtv-auth'); } catch (e) {} fetch('/__logout', { method: 'POST' }).catch(() => {}).finally(() => location.replace('index.html')); }
function topbar(current) {
  const links = [['home.html', 'Home'], ['viewer.html?mode=explore', 'Free style'], ['modules.html', 'Modules'], ['test.html', 'Test']];   // the same four links on every page (viewer.html has its own copy); About is in the footer
  return '<div class="top"><div class="wrap"><a class="brand" href="home.html">' + MARK + '<span>' + SITE.name + '</span></a><nav>' +
    links.map(([h, t]) => '<a href="' + h + '"' + (t === current ? ' aria-current="page"' : '') + '>' + t + '</a>').join('') +
    '<a href="#" id="signout">Sign out</a></nav></div></div>';
}
function mountTop(current) { document.body.insertAdjacentHTML('afterbegin', topbar(current)); document.getElementById('signout').addEventListener('click', (e) => { e.preventDefault(); signOut(); }); }
function esc(s) { return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]); }
function done() { try { return JSON.parse(localStorage.getItem('rtv-done') || '{}'); } catch (e) { return {}; } }
async function data() {
  const [mods, les] = await Promise.all([fetch('modules.json').then((r) => r.json()), fetch('lessons.json').then((r) => r.json())]);
  const byId = Object.fromEntries(les.map((l) => [l.id, l]));
  return { mods, les, byId };
}
function progress(m) { if (!m.lessons) return [0, 0]; const d = done(); return [m.lessons.filter((id) => d[id]).length, m.lessons.length]; }
function footer() { return '<footer><div class="wrap">Free teaching resource for anatomy on radiotherapy imaging. Not for clinical use: outlines are teaching approximations. Scans are open-licence research data with no patient-identifiable information. <a href="about.html">About and credits</a></div></footer>'; }
