#!/usr/bin/env python3
"""Takes a test in a headless phone-sized browser and saves a screenshot of every question and of the result.
  python3 tools/test_builder/take.py baseline OUTDIR [right|wrong|skip]
'right' answers every question with the key (score must be full marks), 'wrong' answers every one wrongly (score must be 0)."""
import sys, os, re, json, asyncio, threading, functools, http.server
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol
tid, out, how = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else 'right')
os.makedirs(out, exist_ok=True)
T = json.load(open(os.path.join(vol.SITE, 'tests.json')))[tid]
H = re.search(r"hash: '([0-9a-f]{64})'", open(os.path.join(vol.SITE, 'site.js')).read()).group(1)
class Qh(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8766), functools.partial(Qh, directory=vol.SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def target(q, inside=True):
    """a picture point (col, row) inside the structure (or, for a wrong tap, far from it)"""
    C = vol.case(q['case'], q.get('phase', 0)); lab = vol.cut(C['sg'], q['view'], q['at']['s'])
    m = np.isin(lab, [C['byKey'][k]['id'] for k in [q['key']] + q.get('also', [])])
    dt = ndi.distance_transform_edt(m if inside else ~m); r, c = np.unravel_index(dt.argmax(), dt.shape)
    sx, sy = vol.aspect(C['pix'], q['view']); return c, r, m.shape[1], m.shape[0], sy / sx
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        ctx = await b.new_context(viewport={'width': 390, 'height': 780}, has_touch=True, device_scale_factor=2)
        await ctx.add_init_script("try{localStorage.setItem('rtv-auth','%s')}catch(e){}" % H)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8766/test.html'); await pg.wait_for_selector('.tcard'); await pg.screenshot(path=f'{out}/00_list.png')
        await pg.goto(f'http://127.0.0.1:8766/test.html?t={tid}'); await pg.wait_for_selector('#fresh'); await pg.screenshot(path=f'{out}/00_intro.png')
        await pg.click('#fresh'); qs = T['questions']
        if T.get('draw'):   # a module test: this sitting's questions are the ids the page drew
            mc = json.load(open(os.path.join(vol.SITE, T['pool']['file'])))
            pool = {q['id']: q for q in qs}; pool.update({q['id']: dict(q, case=None, type='clinical' if q.get('set') else 'mcq') for q in mc if q.get('m') == T['pool']['m']})
            qs = [pool[i] for i in (await pg.evaluate("JSON.parse(localStorage.getItem('rtv-test-run')).ids"))]
        for i, q in enumerate(qs):
            await pg.wait_for_function(f"document.querySelector('.thead b').textContent.startsWith('Question {i + 1} ')")
            if q.get('case'): await pg.wait_for_selector('#stage canvas', timeout=120000); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'{out}/{q["id"]}.png')
            if q.get('case'): await pg.locator('#stage').screenshot(path=f'{out}/{q["id"]}_stage.png')
            if how != 'skip':
                if q['type'] == 'tap':
                    c, r, W, Hh, asp = target(q, how == 'right'); bx = await pg.locator('#stage canvas').bounding_box()
                    k = q['at'].get('box') or [0, 0, 1, 1]; bw = (k[2] - k[0]) * W; bh = (k[3] - k[1]) * Hh * asp
                    s = min(bx['width'] / bw, bx['height'] / bh) * 0.98; ox = (bx['width'] - bw * s) / 2 - k[0] * W * s; oy = (bx['height'] - bh * s) / 2 - k[1] * Hh * asp * s
                    await pg.touchscreen.tap(bx['x'] + ox + (c + .5) * s, bx['y'] + oy + (r + .5) * s * asp)
                else:
                    want = q['a'] if how == 'right' else (q['a'] + 1) % len(q['opts'])
                    await pg.click(f'#opts [data-i="{want}"]')
                await pg.wait_for_timeout(120); await pg.screenshot(path=f'{out}/{q["id"]}_done.png')
            await pg.click('#next')
        await pg.wait_for_selector('.big'); await pg.screenshot(path=f'{out}/zz_result.png', full_page=True)
        print('score:', (await pg.locator('.big').inner_text()).replace('\n', ' '), '| errors:', errs)
        print(json.dumps(await pg.evaluate("JSON.parse(localStorage.getItem('rtv-tests'))"))[:600])
        if tid != 'baseline':
            await pg.goto(f'http://127.0.0.1:8766/module.html?m={tid}'); await pg.wait_for_selector('.btns'); await pg.screenshot(path=f'{out}/zz_module.png')
            await pg.goto('http://127.0.0.1:8766/test.html'); await pg.wait_for_selector('.tcard'); await pg.screenshot(path=f'{out}/zz_list.png', full_page=True)
        await b.close()
asyncio.run(main())
