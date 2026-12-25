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

// ---------- search any structure (Home and the viewer's top bar) ----------
// search.json lists every outlined structure on every scan: {t: {scan id: title}, s: [[name, key, scan id], ...]} (rebuild with tools/build_search.py)
const FIND = {
  abbr: { sma: 'superior mesenteric artery', smv: 'superior mesenteric vein', ima: 'inferior mesenteric artery', imv: 'inferior mesenteric vein', ivc: 'inferior vena cava', svc: 'superior vena cava',
    cia: 'common iliac artery', civ: 'common iliac vein', eia: 'external iliac artery', eiv: 'external iliac vein', iia: 'internal iliac artery', iiv: 'internal iliac vein',
    cfa: 'femoral artery', sfa: 'femoral artery', cfv: 'femoral vein', cca: 'common carotid artery', ica: 'internal carotid artery', eca: 'external carotid artery', ijv: 'internal jugular vein',
    lad: 'left anterior descending artery', imc: 'internal mammary', scm: 'sternocleidomastoid', sij: 'sacroiliac joint', sv: 'seminal vesicle', svs: 'seminal vesicle', pz: 'peripheral zone', tz: 'transition zone',
    csf: 'csf', eac: 'external ear canal', smg: 'submandibular gland', gb: 'gallbladder', rp: 'retropharyngeal', pan: 'para-aortic nodal', pa: 'para-aortic nodal', nvb: 'neurovascular bundle', tmj: 'temporomandibular joint', scf: 'supraclavicular fossa' },
  // other words people use: added to every structure whose name or key matches
  also: [[/oesophag|esophag/, 'esophagus gullet'], [/bladder/, 'urinary'], [/uter/, 'womb'], [/kidney/, 'renal'], [/adrenal/, 'suprarenal'], [/trachea/, 'windpipe'], [/colon|bowel|duoden/, 'intestine'], [/small bowel/, 'jejunum ileum'],
    [/nodal|nodes/, 'lymph ln'], [/hip bone/, 'pelvis innominate'], [/foramen/, 'foramina'], [/neural foramen/, 'intervertebral exit'], [/^c1\b/, 'atlas'], [/^c2\b/, 'axis'], [/dens/, 'peg odontoid'], [/iliopsoas|psoas/, 'psoas iliacus'], [/pubic symphysis/, 'symphysis pubis'],
    [/coccyx/, 'tailbone'], [/internal mammary/, 'thoracic imn'], [/heart/, 'cardiac'], [/liver/, 'hepatic'], [/spleen/, 'splenic'], [/lung|lobe/, 'pulmonary'], [/cerebell/, 'cerebellum'], [/pituitary/, 'hypophysis'], [/eye/, 'orbit'], [/facet/, 'zygapophyseal'],
    [/ischioanal/, 'ischiorectal'], [/brachiocephalic/, 'innominate'], [/parotid|submandibular/, 'salivary'], [/laryn/, 'larynx'], [/pharyn/, 'pharynx'], [/anal canal/, 'anus sphincter'], [/vertebra/, 'spine'], [/clavicle/, 'collarbone'], [/sternum/, 'breastbone'], [/scapula/, 'shoulder blade'], [/caecum/, 'cecum'],
    [/thecal sac/, 'dura'], [/ disc/, 'disk intervertebral']],
  idx: null
};
const findWords = (t) => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim().split(' ').filter(Boolean);
// edits needed to turn a into b (or into the start of b), stopping at max + 1
function findEdits(a, b, max) {
  let row = Array.from({ length: b.length + 1 }, (_, j) => j), prev2 = null;
  for (let i = 1; i <= a.length; i++) { const nx = [i]; for (let j = 1; j <= b.length; j++) { nx[j] = Math.min(row[j] + 1, nx[j - 1] + 1, row[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (prev2 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) nx[j] = Math.min(nx[j], prev2[j - 2] + 1); } prev2 = row; row = nx; if (Math.min(...nx) > max) return max + 1; }
  return Math.min(...row.slice(Math.max(0, a.length - 1)));
}
async function findIndex() {
  if (FIND.idx) return FIND.idx;
  const j = await fetch('search.json').then((r) => r.json());
  FIND.rows = j.s.map(([n, k, c]) => { const t = (n + ' ' + k.replace(/_/g, ' ')).toLowerCase(), main = findWords(n); return { n, k, c, main, all: [...new Set(main.concat(findWords(k), FIND.also.filter(([re]) => re.test(n.toLowerCase()) || re.test(t)).flatMap(([, w]) => w.split(' '))))] }; });
  return (FIND.idx = j);
}
function findScore(w, r) {
  let best = 0;
  for (const x of r.all) { const m = r.main.includes(x) ? 1 : 0; const s = x === w ? 6 + m : x.startsWith(w) ? 4 + m : w.length > 2 && x.includes(w) ? 2 + m : 0; if (s > best) best = s; }
  if (!best && w.length >= 4 && !/\d/.test(w)) { const max = w.length >= 8 ? 2 : 1; for (const x of r.all) if (x.length >= 4 && x[0] === w[0] && findEdits(w, x, max) <= max) return 1; }
  return best;
}
// matches grouped by scan: [{ c, title, rows: [{ n, k }], more }], the scan on screen first
function findStructures(q, cur) {
  const raw = findWords(q.replace(/\b([ctl])(\d+) ?[/-] ?(\d+)\b/gi, '$1$2 $1$3')).filter((w) => !['the', 'of', 'and'].includes(w)); if (!FIND.idx || !raw.length || raw.join('').length < 2) return null;
  const ws = raw.flatMap((w) => FIND.abbr[w] ? findWords(FIND.abbr[w]) : [w]), sided = ws.includes('left') || ws.includes('right'), by = {};
  for (const r of FIND.rows) {
    let s = 0; for (const w of ws) { const x = findScore(w, r); if (!x) { s = 0; break; } s += x; } if (!s) continue;
    if (r.main[0] === ws[0] || ((r.main[0] === 'right' || r.main[0] === 'left') && r.main[1] === ws[0])) s += 1;
    // right and left share one row (the right side opens) unless a side was typed
    const plain = r.n.replace(/ \((draft|.*draft split).*\)/, ''), n0 = sided ? plain : plain.replace(/^(Right|Left) /, ''), n = n0[0].toUpperCase() + n0.slice(1), g = by[r.c] || (by[r.c] = new Map()), had = g.get(n);
    if (!had) g.set(n, { n, k: r.k, s: s - r.main.length * 0.05, both: !sided && plain !== n0 }); else if (/right/.test(r.k)) had.k = r.k;
  }
  const out = Object.entries(by).map(([c, g]) => { const a = [...g.values()].sort((x, y) => y.s - x.s), lim = c === cur ? 8 : 5; return { c, title: FIND.idx.t[c] || c, best: a[0].s, rows: a.slice(0, lim), more: Math.max(0, a.length - lim) }; });
  // a weak match (a typo or the middle of a word) is dropped when a good one exists
  const top = Math.max(0, ...out.map((g) => g.best)), keep = out.map((g) => Object.assign(g, { rows: g.rows.filter((r) => r.s >= top - 3.2) })).filter((g) => g.rows.length);
  keep.sort((a, b) => (b.c === cur) - (a.c === cur) || b.best - a.best); keep.said = raw.length === 1 && FIND.abbr[raw[0]]; return keep;
}
// joins a search box to its results box. opts: cur() = scan on screen, pick(scan, key) = true if it was opened without leaving the page, min = text shown before anything is typed
function bindFind(input, box, opts) {
  opts = opts || {}; let act = -1;
  const rows = () => [...box.querySelectorAll('a')];
  const mark = (i) => { const a = rows(); act = a.length ? (i + a.length) % a.length : -1; a.forEach((x, k) => { x.setAttribute('aria-selected', String(k === act)); if (k === act) { input.setAttribute('aria-activedescendant', x.id); x.scrollIntoView({ block: 'nearest' }); } }); if (act < 0) input.removeAttribute('aria-activedescendant'); };
  const run = () => {
    const cur = opts.cur && opts.cur(), g = findStructures(input.value, cur);
    if (!g) { box.innerHTML = opts.min || ''; box.hidden = !opts.min; input.setAttribute('aria-expanded', 'false'); act = -1; return; }
    box.hidden = false; input.setAttribute('aria-expanded', 'true'); let n = 0;
    box.innerHTML = g.length ? g.map((s) => '<div role="group" aria-label="' + esc(s.title) + '"><h3>' + esc(s.title) + (s.c === cur ? ' <em>this scan</em>' : '') + '</h3>' + s.rows.map((r) => '<a role="option" id="fr' + n++ + '" data-c="' + esc(s.c) + '" data-k="' + esc(r.k) + '" href="viewer.html?case=' + encodeURIComponent(s.c) + '&find=' + encodeURIComponent(r.k) + '"><b>' + esc(r.n) + '</b>' + (r.both ? '<small>right and left</small>' : '') + '</a>').join('') + (s.more ? '<p>and ' + s.more + ' more on this scan: type more of the name</p>' : '') + '</div>').join('')
      : '<p>' + (g.said ? esc(g.said[0].toUpperCase() + g.said.slice(1)) + ' is not outlined on any scan yet.' : 'Nothing found. Try a shorter word, or another name for it.') + '</p>';
    box.scrollTop = 0; mark(g.length ? 0 : -1);
  };
  input.setAttribute('role', 'combobox'); input.setAttribute('aria-controls', box.id); input.setAttribute('aria-autocomplete', 'list'); box.setAttribute('role', 'listbox');
  const ready = () => findIndex().then(run).catch(() => { box.hidden = false; box.innerHTML = '<p>The search did not load. Check your connection.</p>'; });
  input.addEventListener('focus', ready); input.addEventListener('input', () => (FIND.idx ? run() : ready()));
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); mark(act + 1); } else if (e.key === 'ArrowUp') { e.preventDefault(); mark(act - 1); }
    else if (e.key === 'Enter') { const a = rows()[act]; if (a) { e.preventDefault(); a.click(); } }
  });
  box.addEventListener('click', (e) => { const a = e.target.closest('a'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; if (opts.pick && opts.pick(a.dataset.c, a.dataset.k)) e.preventDefault(); });
}
