import asyncio, re, sys, os, threading, functools, http.server
SITE='/home/claude/rtanatomy/site'
Hh = '1'  # any value marks this browser as signed in (the server checks the real code)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),functools.partial(http.server.SimpleHTTPRequestHandler,directory=SITE)); srv.RequestHandlerClass.log_message=lambda *a:None
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def go():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b=await p.chromium.launch(args=['--no-sandbox'],**kw)
        ctx=await b.new_context(viewport={'width':390,'height':780})
        await ctx.add_init_script("try{localStorage.setItem('rtv-auth','%s');localStorage.setItem('rtv-guide','1')}catch(e){}"%Hh)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)[:200]))
        for find in sys.argv[1:] or ['cervix_mr']:
            await pg.goto(f'http://127.0.0.1:8766/viewer.html?case=gmri&mode=explore&find={find}&view=ax')
            await pg.wait_for_function("document.querySelector('canvas') && (!document.querySelector('#load') || document.querySelector('#load').hidden || !document.querySelector('#load').offsetParent)",timeout=120000)
            await pg.wait_for_timeout(1500)
            await pg.locator('[data-v="ax"]').first.click(); await pg.wait_for_timeout(800)
            for ph in ('DWI (b 800)','T2'):
                await pg.get_by_text(ph,exact=True).first.click(); await pg.wait_for_timeout(2500)
                await pg.screenshot(path=f'/root/w/img/phone_{find}_{ph}.png')
            for v in ('sag','cor'):
                btn=pg.locator(f'[data-v="{v}"]').first
                if await btn.count(): await btn.click(); await pg.wait_for_timeout(700)
                await pg.screenshot(path=f'/root/w/img/phone_{find}_{v}.png')
        print('errors',errs); await b.close()
asyncio.run(go())
