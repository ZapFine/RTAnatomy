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
        for need in ('title', 'where', 'credit', 'licence'):
            if not p.get(need): fail(f'cadaver.json {k}: no {need}')
        m = p.get('mark')
        if m and not (len(m) == 2 and all(0 <= v <= 1 for v in m)): fail(f'cadaver.json {k}: mark must be two fractions')
# 2. browser
H = re.search(r"hash: '([0-9a-f]{64})'", open(os.path.join(SITE, 'site.js')).read()).group(1)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
async def browse():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        for w, h in ((390, 780), (1280, 800)):
            ctx = await b.new_context(viewport={'width': w, 'height': h})
            await ctx.add_init_script("try{localStorage.setItem('rtv-auth','%s')}catch(e){}" % H)
            pages = ['home.html', 'modules.html', 'about.html'] + (['viewer.html?case=%s&mode=explore' % c for c in ids] if w == 390 else ['viewer.html?mode=explore', 'viewer.html?mode=quiz'])
            for u in pages:
                pg = await ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
                await pg.goto('http://127.0.0.1:8765/' + u)
                if 'viewer' in u:
                    try: await pg.wait_for_function("document.querySelector('canvas') && (!document.querySelector('#load') || document.querySelector('#load').hidden || !document.querySelector('#load').offsetParent)", timeout=90000)
                    except Exception: fail(f'{u} ({w}px): scan did not finish loading: ' + ((await pg.locator('#load').inner_text())[:80] if await pg.locator('#load').count() else ''))
                else: await pg.wait_for_timeout(800)
                if pg.url.endswith('index.html') or pg.url.rstrip('/').endswith(':8765'): fail(f'{u}: bounced to sign-in')
                if errs: fail(f'{u} ({w}px): {errs[:2]}')
                await pg.close()
            await ctx.close()
        await b.close()
try: asyncio.run(browse())
except ImportError: print('WARN playwright not installed: browser checks skipped (pip install playwright)')
print('CHECK ' + ('FAILED: %d problem(s)' % len(bad) if bad else 'PASSED'))
sys.exit(1 if bad else 0)
