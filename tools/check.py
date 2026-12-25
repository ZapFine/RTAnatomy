#!/usr/bin/env python3
"""Smoke test for the site. Run from the repo root before every push:  python3 tools/check.py
Checks the data files, then opens the main pages and every scan in a headless browser.
Needs: pip install playwright (Chrome at /usr/bin/google-chrome, or `playwright install chromium`)."""
import json, os, re, sys, threading, functools, http.server, asyncio
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
bad = []
def fail(m): bad.append(m); print('FAIL', m)
def load(n):
    try: return json.load(open(os.path.join(SITE, n)))
    except Exception as e: fail(f'{n}: {e}'); return None
# 1. data files
for n in sorted(os.listdir(SITE)):
    p = os.path.join(SITE, n)
    if os.path.getsize(p) > 20_000_000: fail(f'{n} is over 20 MB (Cloudflare limit is 25 MiB a file: split it into parts)')
    if n.endswith('.json'): load(n)
cases = load('cases.json') or []; mods = load('modules.json') or []; lessons = load('lessons.json') or []
ids = [c['id'] for c in cases]
for c in ids:
    info = load(c + '_case.json') or {}
    files = list(info.get('ct', [])) + list(info.get('seg', [])) + list(info.get('pet', [])) + [info.get('labels')]
    for ph in info.get('phases') or []: files += list(ph.get('ct', [])) + list(ph.get('seg', []))
    for f in files:
        if not f or not os.path.exists(os.path.join(SITE, f)): fail(f'{c}: missing file {f}')
lid = {l['id'] for l in lessons}
for m in mods:
    for l in m.get('lessons') or []:
        if l not in lid: fail(f'module {m["id"]}: unknown lesson {l}')
    for c in m.get('cases') or []:
        if c not in ids: fail(f'module {m["id"]}: unknown case {c}')
for l in lessons:
    if l.get('case') and l['case'] not in ids: fail(f'lesson {l["id"]}: unknown case {l["case"]}')
# cadaver pictures: file present, small enough, credited, and the key is used on some scan
cad = load('cadaver.json') or {}
allkeys = set()
for c in ids:
    for l in load((load(c + '_case.json') or {}).get('labels') or c + '_labels.json') or []:
        k = l['key']; allkeys |= {k, re.sub(r'_(left|right)$', '', k), re.sub(r'_(left|right)(?=_)', '', k)}
for k, ps in cad.items():
    if k not in allkeys: fail(f'cadaver.json: key {k} is not a structure on any scan')
    for p in ps:
        f = os.path.join(SITE, p.get('img', ''))
        if not os.path.isfile(f): fail(f'cadaver.json {k}: missing picture {p.get("img")}')
        elif os.path.getsize(f) > 400_000: fail(f'cadaver.json {k}: {p["img"]} is over 400 KB')
        elif not os.path.isfile(f.replace('cadaver/', 'cadaver/thumbs/')): fail(f'cadaver.json {k}: no small picture for {p["img"]}: run python3 tools/make_thumbs.py')
        for need in ('title', 'where', 'credit', 'licence'):
            if not p.get(need): fail(f'cadaver.json {k}: no {need}')
        m = p.get('mark')
        if m and not (len(m) == 2 and all(0 <= v <= 1 for v in m)): fail(f'cadaver.json {k}: mark must be two fractions')
# search.json must list every structure on every scan
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_search
try:
    if build_search.build() != load('search.json'): fail('search.json is out of date: run python3 tools/build_search.py')
except Exception as e: fail(f'search index: {e}')
# tests (tests.json): every question must point at a real scan, slice and structure, and the answer key must be usable
import gzip, base64, struct
def segvol(c, phase=0):
    info = load(c + '_case.json') or {}; ph = (info.get('phases') or [info])[phase if info.get('phases') else 0]
    raw = gzip.decompress(base64.b64decode(''.join(open(os.path.join(SITE, f)).read() for f in ph['seg'])))
    nx, ny, nz = struct.unpack_from('<3h', raw, 42); off = int(round(struct.unpack_from('<f', raw, 108)[0]))
    return raw[off:off + nx * ny * nz], nx, ny, nz, {l['key']: l['id'] for l in load(info.get('labels') or c + '_labels.json') or []}
tests = load('tests.json') if os.path.exists(os.path.join(SITE, 'tests.json')) else {}
segs = {}
for tid, t in (tests or {}).items():
    qs = t.get('questions') or []; seen = set()
    if tid == 'baseline' and len(qs) != 30: fail(f'tests.json baseline: {len(qs)} questions, should be 30')
    if not t.get('title') or not t.get('mins'): fail(f'tests.json {tid}: needs a title and mins')
    if t.get('draw'):   # a module test: so many questions drawn from its spotters here and from its tagged questions in mcq.json
        pm = [q for q in (load((t.get('pool') or {}).get('file', 'mcq.json')) or []) if q.get('m') == (t.get('pool') or {}).get('m')]
        have = {'spot': len(qs), 'mcq': sum(1 for q in pm if not q.get('set')), 'clinical': sum(1 for q in pm if q.get('set'))}
        for k, n in t['draw'].items():
            if have.get(k, 0) < n: fail(f'tests.json {tid}: draws {n} {k} questions but the pool has {have.get(k, 0)}')
        pid = [q.get('id') for q in pm] + [q.get('id') for q in qs]
        if None in pid or len(pid) != len(set(pid)): fail(f'tests.json {tid}: a pool question has no id, or an id is repeated')
        for q in pm:
            w = f'mcq.json {q.get("id")}'
            if not (q.get('stem') and q.get('explain') and q.get('region') and q.get('label')): fail(w + ': needs stem, explain, region and label')
            if not (isinstance(q.get('opts'), list) and len(q['opts']) == 5 and len(set(q['opts'])) == 5 and q.get('a') in range(5)): fail(w + ': needs 5 different options and an answer 0 to 4')
            if q.get('key') not in allkeys: fail(w + ': key is not a structure on any scan')
            if q.get('set') and not re.search(r'\b(19|20)\d\d\b', q['explain']): fail(w + ': a clinical question must name its guideline and year in the explanation')
    for q in qs:
        w = f'tests.json {tid} {q.get("id")}'
        if not q.get('id') or q['id'] in seen: fail(w + ': missing or repeated id')
        seen.add(q.get('id'))
        if not q.get('ask') or not q.get('region') or q.get('type') not in ('tap', 'name', 'level', 'mcq', 'clinical'): fail(w + ': needs ask, region and a known type')
        if q.get('type') != 'tap' and not (isinstance(q.get('opts'), list) and len(q['opts']) == 5 and len(set(q['opts'])) == 5 and q.get('a') in range(5)): fail(w + ': needs 5 different options and an answer 0 to 4')
        if not q.get('case'):
            if q.get('type') == 'tap': fail(w + ': a tap question needs a scan')
            continue
        if q['case'] not in ids: fail(w + f': unknown scan {q["case"]}'); continue
        k = (q['case'], q.get('phase', 0))
        if k not in segs:
            try: segs[k] = segvol(*k)
            except Exception as e: fail(w + f': outlines did not load ({e})'); continue
        sg, nx, ny, nz, keyid = segs[k]; v = q.get('view'); at = q.get('at') or {}; s0 = at.get('s')
        n = {'ax': nz, 'cor': ny, 'sag': nx}.get(v)
        if n is None or not isinstance(s0, int) or not 0 <= s0 < n: fail(w + ': bad view or slice'); continue
        want = [keyid.get(x) for x in [q.get('key')] + (q.get('also') or [])]
        if None in want: fail(w + ': structure key is not on this scan'); continue
        sl = sg[s0 * nx * ny:(s0 + 1) * nx * ny] if v == 'ax' else b''.join(sg[z * nx * ny + s0 * nx:z * nx * ny + (s0 + 1) * nx] for z in range(nz)) if v == 'cor' else sg[s0::nx]
        if not any(i in sl for i in want): fail(w + f': {q["key"]} is not on {v} slice {s0}')
        if q.get('mark', 'arrow' if q['type'] != 'tap' else 'none') == 'arrow':
            p = at.get('p'); W, H = (nx, ny) if v == 'ax' else (nx, nz) if v == 'cor' else (ny, nz)
            if not p: fail(w + ': arrow question has no point'); continue
            c, r = min(W - 1, int(p[0] * W)), min(H - 1, int(p[1] * H))      # screen column and row -> voxel (same flips as the viewer)
            vox = (nx - 1 - c) + (ny - 1 - r) * nx + s0 * nx * ny if v == 'ax' else (nx - 1 - c) + s0 * nx + (nz - 1 - r) * nx * ny if v == 'cor' else s0 + (ny - 1 - c) * nx + (nz - 1 - r) * nx * ny
            if sg[vox] not in want: fail(w + f': the arrow tip is not on {q["key"]}')
# 2. browser
H = '1'  # any value marks this browser as signed in (the server checks the real code)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
# one screen: in every mode the page must not scroll, Next must be on screen and not covered, and the scan must keep a readable height
FIT = '''() => { const R = (e) => e.getBoundingClientRect(), up = (q) => [...document.querySelectorAll(q)].find((e) => e.offsetParent), d = document.documentElement, st = up('.stage'), n = up('#qnext,#lNext,#next'), out = [];
  if (d.scrollHeight > innerHeight + 1 || document.body.scrollHeight > innerHeight + 1) out.push('page scrolls: ' + document.body.scrollHeight + ' px'); if (d.scrollWidth > innerWidth) out.push('page is too wide');
  if (st && R(st).height < innerHeight * 0.33) out.push('scan only ' + Math.round(R(st).height) + ' px high');
  if (n) { const b = R(n), t = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); if (b.bottom > innerHeight || t !== n) out.push('Next is not on screen'); } return out.join('; '); }'''
async def onescreen(b):
    for w, h in ((390, 664), (390, 844), (768, 1024), (1280, 720)):
        ctx = await b.new_context(viewport={'width': w, 'height': h})
        await ctx.add_init_script("try{localStorage.setItem('rtv-auth','1');localStorage.setItem('rtv-guide','1')}catch(e){}")
        async def fits(pg, what):
            await pg.wait_for_timeout(200); r = await pg.evaluate(FIT)
            if r: fail(f'one screen, {what} ({w}x{h}): {r}')
        for u in ('viewer.html?case=gyn&find=uterus', 'viewer.html?lesson=intro-ct', 'viewer.html?case=gyn&mode=quiz', 'test.html?t=baseline'):
            pg = await ctx.new_page()
            try:
                await pg.goto('http://127.0.0.1:8765/' + u)
                if 'viewer' in u: await pg.wait_for_function("document.querySelector('#load').hidden && document.body.classList.contains('fit')", timeout=90000)
                else: await pg.click('#fresh'); await pg.wait_for_function("!document.querySelector('#load')", timeout=90000)
                await fits(pg, u)
                if 'quiz' in u:
                    for t in ('name', 'find', 'mcq', 'nodes', 'spot', 'spott'):
                        await pg.select_option('#qtSel', t); await fits(pg, 'quiz ' + t)
                        if await pg.locator('#ssBtn').is_visible(): fail('structure search is showing during a quiz')
                        if t in ('name', 'mcq', 'nodes'): await pg.locator('#qopts button').first.click(); await fits(pg, 'quiz ' + t + ' answered')
            except Exception as e: fail(f'one screen, {u} ({w}x{h}): {str(e)[:120]}')
            await pg.close()
        await ctx.close()
async def browse():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        for w, h in ((390, 780), (1280, 800)):
            ctx = await b.new_context(viewport={'width': w, 'height': h})
            await ctx.add_init_script("try{localStorage.setItem('rtv-auth','%s')}catch(e){}" % H)
            pages = ['home.html', 'modules.html', 'about.html', 'test.html', 'test.html?t=baseline', 'test.html?t=gynae', 'module.html?m=gynae', 'test.html?t=spine', 'module.html?m=spine', 'test.html?t=pet', 'module.html?m=pet', 'test.html?t=foundations', 'module.html?m=foundations', 'test.html?t=rectal', 'module.html?m=rectal', 'contour.html?case=mpelvis&find=prostate', 'contour.html?case=wspine'] + (['viewer.html?case=%s&mode=explore' % c for c in ids] if w == 390 else ['viewer.html?mode=explore', 'viewer.html?mode=quiz'])
            pages += ['test.html?t=prostate', 'module.html?m=prostate']
            for u in pages:
                pg = await ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                await pg.goto('http://127.0.0.1:8765/' + u)
                if 'viewer' in u or 'contour.html?case=mpelvis' in u:
                    try: await pg.wait_for_function("document.querySelector('canvas') && (!document.querySelector('#load') || document.querySelector('#load').hidden || !document.querySelector('#load').offsetParent)", timeout=90000)
                    except Exception: fail(f'{u} ({w}px): scan did not finish loading: ' + ((await pg.locator('#load').inner_text())[:80] if await pg.locator('#load').count() else ''))
                else: await pg.wait_for_timeout(800)
                if pg.url.endswith('index.html') or pg.url.rstrip('/').endswith(':8765'): fail(f'{u}: bounced to sign-in')
                if errs: fail(f'{u} ({w}px): {errs[:2]}')
                await pg.close()
            await ctx.close()
        await onescreen(b)
        await b.close()
try: asyncio.run(browse())
except ImportError: print('WARN playwright not installed: browser checks skipped (pip install playwright)')
print('CHECK ' + ('FAILED: %d problem(s)' % len(bad) if bad else 'PASSED'))
sys.exit(1 if bad else 0)
