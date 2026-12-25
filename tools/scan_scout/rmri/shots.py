import asyncio,sys,os,json,threading,functools,http.server
S='/home/claude/rt-rectal/site'; O='/root/rc/sh/'; os.makedirs(O,exist_ok=True)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8791),functools.partial(http.server.SimpleHTTPRequestHandler,directory=S)); srv.RequestHandlerClass.log_message=lambda *a:None
threading.Thread(target=srv.serve_forever,daemon=True).start()
async def go():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
        b=await p.chromium.launch(args=['--no-sandbox'],**kw); c=await b.new_context(viewport={'width':390,'height':780})
        await c.add_init_script("try{localStorage.setItem('rtv-auth','1');localStorage.setItem('rtv-guide','1')}catch(e){}")
        L={l['id']:l for l in json.load(open(S+'/lessons.json'))}
        for lid in sys.argv[1:]:
            pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200]))
            await pg.goto(f'http://127.0.0.1:8791/viewer.html?m=rectal&lesson={lid}')
            n=len(L[lid].get('steps') or L[lid]['tour'])
            for i in range(n):
                await pg.wait_for_function(f"document.querySelector('#lCount')&&document.querySelector('#lCount').textContent.startsWith('Step {i+1} of')",timeout=180000)
                await pg.wait_for_function("document.querySelector('#load').hidden",timeout=180000); await pg.wait_for_timeout(700)
                if 'tour' in L[lid]: await pg.click('#lReveal'); await pg.wait_for_timeout(300)
                await pg.screenshot(path=f'{O}{lid}_{i+1:02d}.png')
                if i<n-1: await pg.click('#lNext')
            print(lid,n,er); await pg.close()
        await b.close()
asyncio.run(go())
