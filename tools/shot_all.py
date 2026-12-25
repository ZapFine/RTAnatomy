#!/usr/bin/env python3
"""Screenshots of the scan canvas as a user sees it, for judging image quality.
python3 tools/shot_all.py OUTDIR [case ...]     (each case: ax, cor, sag at 390 px wide, device scale 2, and ax at 1280)
Add NAME=key (e.g. headneck=mandible) to open on that structure."""
import asyncio, sys, os, threading, functools, http.server, json
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
cases = sys.argv[2:] or sorted(f[:-10] for f in os.listdir(SITE) if f.endswith('_case.json'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=SITE)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
async def go():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        for size, vp, dpr, views in (('phone', (390, 780), 2, ('ax', 'cor', 'sag')), ('desk', (1280, 900), 1, ('ax',))):
            for c in cases:
                c, _, key = c.partition('=')
                ctx = await b.new_context(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=dpr)   # a new context per scan frees its memory
                await ctx.add_init_script("try{localStorage.setItem('rtv-auth','1');localStorage.setItem('rtv-guide','1')}catch(e){}")
                pg = await ctx.new_page(); pg.on('pageerror', lambda e: print(c, 'ERR', str(e)[:200]))
                await pg.goto(f'http://127.0.0.1:{port}/viewer.html?case={c}&mode=explore' + (f'&find={key}' if key else ''))
                await pg.wait_for_function("document.querySelector('#load').hidden", timeout=180000); await pg.wait_for_timeout(900)
                for v in views:
                    btn = pg.locator(f'[data-v="{v}"]').first
                    if await btn.is_visible(): await btn.click(); await pg.wait_for_timeout(500)
                    elif v != 'sag': continue
                    await pg.screenshot(path=f'{out}/{c}{"_" + key if key else ""}_{size}_{v}.jpg', type='jpeg', quality=88)
                await ctx.close(); print(size, c, flush=True)
        await b.close()
asyncio.run(go())
