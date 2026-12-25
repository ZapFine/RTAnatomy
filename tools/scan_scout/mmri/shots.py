#!/usr/bin/env python3
"""Phone-size screenshot of every step of the given lessons.  shots.py OUTDIR lesson-id ..."""
import asyncio, sys, os, json, threading, functools, http.server
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'site')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE)); threading.Thread(target=srv.serve_forever, daemon=True).start(); PORT = srv.server_address[1]
out = sys.argv[1]; os.makedirs(out, exist_ok=True); L = {l['id']: l for l in json.load(open(SITE + '/lessons.json'))}
async def go():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw); ctx = await b.new_context(viewport={'width': 390, 'height': 844})
        await ctx.add_init_script("try{localStorage.setItem('rtv-auth','1');localStorage.setItem('rtv-guide','1')}catch(e){}")
        for lid in sys.argv[2:]:
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await pg.goto(f'http://127.0.0.1:{PORT}/viewer.html?m=prostate&lesson={lid}')
            await pg.wait_for_function("document.querySelector('#lCount') && document.querySelector('#lCount').textContent.includes('Step 1')", timeout=120000)
            n = len(L[lid].get('steps') or L[lid]['tour'])
            for i in range(n):
                await pg.wait_for_function(f"document.querySelector('#lCount').textContent.startsWith('Step {i + 1} ') && (document.querySelector('#load').hidden || !document.querySelector('#load').offsetParent)", timeout=120000); await pg.wait_for_timeout(700)
                await pg.screenshot(path=f'{out}/{lid}_{i + 1:02d}.png')
                if L[lid].get('tour'):
                    await pg.click('#lReveal'); await pg.wait_for_timeout(150)
                if i < n - 1: await pg.click('#lNext')
            print(lid, n, 'errors', errs); await pg.close()
        await b.close()
asyncio.run(go())
