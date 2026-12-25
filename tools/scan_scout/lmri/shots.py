import asyncio, re, os, sys, threading, functools, http.server
SITE='/home/claude/rtanatomy/site'; OUT='/root/w/shots/'
H = '1'  # any value marks this browser as signed in (the server checks the real code)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),functools.partial(http.server.SimpleHTTPRequestHandler,directory=SITE)); srv.RequestHandlerClass.log_message=lambda *a,**k:None
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def ready(pg): await pg.wait_for_function("document.querySelector('canvas') && (!document.querySelector('#load') || document.querySelector('#load').hidden || !document.querySelector('#load').offsetParent)", timeout=120000); await pg.wait_for_timeout(700)
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':780})
        await ctx.add_init_script("try{localStorage.setItem('rtv-auth','%s');localStorage.setItem('rtv-guide','1')}catch(e){}"%H)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        case=sys.argv[1]
        await pg.goto(f'http://127.0.0.1:8766/viewer.html?case={case}&mode=explore'); await ready(pg)
        await pg.screenshot(path=OUT+f'{case}_sag.png')
        for v,ph in [('ax',3),('cor',0),('ax',0),('sag',3)]:
            if await pg.locator(f'[data-ph="{ph}"]').count(): await pg.evaluate(f"document.querySelector('[data-ph=\"{ph}\"]').click()"); await ready(pg)
            await pg.evaluate(f"document.querySelector('[data-v={v}]').click()"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=OUT+f'{case}_{v}_ph{ph}.png')
        for les in sys.argv[2:]:
            await pg.goto(f'http://127.0.0.1:8766/viewer.html?case={case}&m=spine&lesson={les}'); await ready(pg)
            for i in range(7):
                await pg.wait_for_timeout(900); await ready(pg); await pg.screenshot(path=OUT+f'{les}_{i}.png')
                nx=pg.locator('#lNext')
                if not await nx.is_visible() or await nx.is_disabled(): break
                t=await nx.inner_text()
                if 'Next' not in t: break
                await nx.click()
        print('errors',errs); await b.close()
asyncio.run(main())
