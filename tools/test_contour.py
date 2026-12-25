#!/usr/bin/env python3
"""Draws in the Contour view with a simulated mouse and fingers and checks the result.  python3 tools/test_contour.py [folder for screenshots]"""
import functools, http.server, json, math, os, random, sys, threading
from playwright.sync_api import sync_playwright
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'); OUT = sys.argv[1] if len(sys.argv) > 1 else None; bad = []
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except ConnectionError: pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8771), functools.partial(Q, directory=SITE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:8771/contour.html'
def ok(c, m): print(('ok   ' if c else 'FAIL ') + m, flush=True); c or bad.append(m)
def shot(pg, n):
    if OUT: pg.wait_for_timeout(150); pg.screenshot(path=f'{OUT}/{n}.png')
def ready(pg): pg.wait_for_function("document.querySelector('#load').hidden", timeout=120000); pg.wait_for_timeout(300)
def view(pg):   # px per mm, centre, canvas box
    pg.wait_for_timeout(120); k, cx, cy = map(float, pg.eval_on_selector('#cv', 'e => e.dataset.view').split(',')); b = pg.locator('#cv').bounding_box(); return k, cx, cy, b
def saved(pg, case, i=0):   # {slice: [rings]} and whether interpolated
    return pg.evaluate("""([c, i]) => { const l = JSON.parse(localStorage.getItem('rtc|' + c)), d = JSON.parse(localStorage.getItem('rtc|' + c + '|' + l.list[i].id) || '{}'), o = {}; for (const k in d) { const r = CG.unpack(d[k].replace('~', '')); o[k] = { r, i: d[k][0] === '~', a: CG.totalArea(r), n: r.length, c: CG.centroid(r.slice().sort((a, b) => Math.abs(CG.area(b)) - Math.abs(CG.area(a)))[0]) }; } return { cur: l.cur, z: l.z, sl: o }; }""", [case, i])
def ring(b, x, y, r, turn=1.02, jit=1.0, n=90): return [(b['x'] + x + r * math.cos(t / n * 2 * math.pi) + random.uniform(-jit, jit), b['y'] + y + r * math.sin(t / n * 2 * math.pi) + random.uniform(-jit, jit)) for t in range(int(n * turn) + 1)]
def mouse(pg, P):
    pg.mouse.move(*P[0]); pg.mouse.down(); [pg.mouse.move(*p) for p in P[1:]]; pg.mouse.up(); pg.wait_for_timeout(80)
class Touch:
    def __init__(s, pg): s.c = pg.context.new_cdp_session(pg); s.pg = pg
    def ev(s, t, pts): s.c.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    def draw(s, P): s.ev('touchStart', [P[0]]); [s.ev('touchMove', [p]) for p in P[1:]]; s.ev('touchEnd', []); s.pg.wait_for_timeout(80)
    def two(s, A, B, C, D, n=10): s.ev('touchStart', [A]); s.ev('touchStart', [A, B]); [s.ev('touchMove', [(A[0] + (C[0] - A[0]) * i / n, A[1] + (C[1] - A[1]) * i / n), (B[0] + (D[0] - B[0]) * i / n, B[1] + (D[1] - B[1]) * i / n)]) for i in range(1, n + 1)]; s.ev('touchEnd', []); s.pg.wait_for_timeout(120)
def one_screen(pg, name): 
    r = pg.evaluate("""() => { const h = innerHeight, w = innerWidth, d = document.documentElement, small = [], out = []; document.querySelectorAll('.hd button,.hd a,.hd select,.slices button,.acts button,.tools button,.tr button').forEach((b) => { if (!b.offsetParent) return; const q = b.getBoundingClientRect(); if (q.bottom > h + .5 || q.right > w + .5 || q.left < -.5) out.push(b.id || b.dataset.t); if (q.height < 38 || q.width < 36) small.push((b.id || b.dataset.t) + ' ' + q.width.toFixed() + 'x' + q.height.toFixed()); if (b.scrollWidth > b.clientWidth + 1 && b.tagName === 'BUTTON' && b.id !== 'curBtn') small.push('text cut: ' + b.id); }); return { scroll: Math.max(d.scrollHeight - h, d.scrollWidth - w), out, small, stage: document.querySelector('#stage').clientHeight }; }""")
    ok(r['scroll'] <= 0 and not r['out'] and not r['small'], f'{name}: fits one screen, scan {r["stage"]} px high {r["out"]} {r["small"]}')
random.seed(3)
with sync_playwright() as p:
    kw = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}
    br = p.chromium.launch(args=['--no-sandbox'], **kw)
    def ctx(w, h, touch=False):
        c = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=3 if touch else 1, has_touch=touch, is_mobile=touch); c.add_init_script("try{localStorage.setItem('rtv-auth','1')}catch(e){}"); return c
    errs = []
    # ---- mouse, laptop
    c = ctx(1280, 720); pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(URL + '?case=mpelvis&find=urinary_bladder_male'); ready(pg); one_screen(pg, '1280x720'); shot(pg, 'd1_start')
    pg.click('#clear', force=True) if pg.locator('#clear').is_enabled() else None
    for r in (30, 60, 120, 200):
        k, cx, cy, b = view(pg); mouse(pg, ring(b, b['width'] / 2, b['height'] / 2, r)); s = saved(pg, 'mpelvis'); z = str(int(pg.inner_text('#zv').split('/')[0]) - 1); a = s['sl'][z]['a'] * k * k; e = 100 * (a / (math.pi * r * r) - 1)
        ok(abs(e) < 2 and s['sl'][z]['n'] == 1, f'mouse circle, radius {r} px with 1 px shake: area error {e:.2f}%')
        if r == 120: shot(pg, 'd2_circle')
        pg.click('#undo')
    k, cx, cy, b = view(pg); X, Y = b['width'] / 2, b['height'] / 2
    A = lambda: saved(pg, 'mpelvis')['sl'].get(z, {'a': 0, 'n': 0}); mm2 = lambda px2: px2 / k / k
    mouse(pg, ring(b, X, Y, 100)); a0 = A()['a']
    mouse(pg, [(b['x'] + X + 60 + 0 * i, b['y'] + Y - 60 + i * 0) for i in range(1)] + [(b['x'] + X + 70 + 90 * math.sin(i / 20 * math.pi), b['y'] + Y - 80 + 160 * i / 20) for i in range(21)]); a1 = A(); ok(a1['n'] == 1 and a1['a'] > a0 * 1.1, f'draw: redrawing one side outwards replaces it (+{100 * (a1["a"] / a0 - 1):.0f}%)'); shot(pg, 'd3_reshape'); pg.click('#undo'); ok(abs(A()['a'] - a0) < 0.1, 'undo'); pg.click('#redo'); ok(abs(A()['a'] - a1['a']) < 0.1, 'redo'); pg.keyboard.press('Control+z'); ok(abs(A()['a'] - a0) < 0.1, 'Ctrl+Z')
    mouse(pg, ring(b, X + 200, Y, 40)); ok(A()['n'] == 2, 'draw: a separate loop adds an island')
    pg.click('[data-t=cut]'); mouse(pg, ring(b, X, Y, 30)); q = A(); ok(q['n'] == 3 and abs(q['a'] - mm2(math.pi * (1e4 + 1600 - 900))) < mm2(700), 'cut: a loop inside makes a hole'); shot(pg, 'd4_hole')
    mouse(pg, [(b['x'] + X + 160 + i * 4, b['y'] + Y + 20) for i in range(21)]); ok(A()['a'] < q['a'] - mm2(500), 'cut: a line across slices a piece off')
    pg.click('[data-t=erase]'); pg.fill('#size', '12'); q = A(); mouse(pg, [(b['x'] + X - 110, b['y'] + Y - 130 + i * 6) for i in range(44)]); ok(A()['a'] < q['a'] - mm2(300), 'erase'); shot(pg, 'd5_erase')
    pg.click('[data-t=nudge]'); pg.fill('#size', '20'); q = A(); mouse(pg, [(b['x'] + X + 50 - i * 0, b['y'] + Y + 60 + i * 2) for i in range(31)]); w = A(); ok(w['a'] > q['a'] and w['n'] == q['n'], f'nudge out (+{w["a"] - q["a"]:.0f} mm²)'); mouse(pg, [(b['x'] + X, b['y'] + Y - 160 + i * 2) for i in range(31)]); ok(A()['a'] < w['a'], 'nudge in'); shot(pg, 'd6_nudge')
    pg.click('[data-t=move]'); q = A(); mouse(pg, [(b['x'] + X + 50, b['y'] + Y + 20 + i) for i in range(31)]); w = A(); ok(abs(w['a'] - q['a']) < 1 and math.hypot(w['c'][0] - q['c'][0], w['c'][1] - q['c'][1]) > 20 / k, 'move')
    pg.click('#clear'); ok(z not in saved(pg, 'mpelvis')['sl'], 'clear slice')
    pg.click('[data-t=points]'); [pg.mouse.click(b['x'] + X + 90 * math.cos(i * math.pi / 4), b['y'] + Y + 90 * math.sin(i * math.pi / 4)) for i in range(8)]; shot(pg, 'd7_points'); pg.mouse.click(b['x'] + X + 90, b['y'] + Y); e = 100 * (A()['a'] / mm2(math.pi * 8100) - 1); ok(abs(e) < 2, f'8 points on a circle: area error {e:.2f}%')
    # interpolate between a small and a large circle 10 slices apart
    pg.click('#clear'); pg.click('[data-t=draw]'); mouse(pg, ring(b, X - 40, Y, 50, jit=0)); [pg.keyboard.press('ArrowUp') for _ in range(10)]; pg.wait_for_timeout(100); mouse(pg, ring(b, X + 40, Y, 100, jit=0)); pg.click('#interp'); pg.wait_for_timeout(700); s = saved(pg, 'mpelvis')['sl']; m = s[str(int(z) + 5)]; e = 100 * (m['a'] / mm2(math.pi * 75 * 75) - 1); ok(len(s) == 11 and m['i'] and abs(e) < 2, f'interpolate: 9 slices filled, middle one {e:.2f}% from the expected area'); [pg.keyboard.press('ArrowDown') for _ in range(5)]; shot(pg, 'd8_interp')
    pg.click('#cpUp'); pg.wait_for_timeout(100); s = saved(pg, 'mpelvis')['sl']; ok(abs(s[str(int(z) + 6)]['a'] - m['a']) < 0.5, 'copy to the next slice'); pg.click('#undo')
    pg.click('#cmp'); shot(pg, 'd9_compare'); print('     ' + pg.inner_text('#res').replace('\n', ' | ')); pg.click('#cmp')
    pg.click('#moreBtn'); pg.click('#growB'); pg.wait_for_timeout(900); g = saved(pg, 'mpelvis')['sl'][str(int(z) + 5)]['a']; e = 100 * (g / (math.pi * (75 / k + 7) ** 2) - 1); ok(abs(e) < 2, f'7 mm margin: {e:.2f}%'); pg.click('#moreBtn'); shot(pg, 'd10_more'); pg.click('#trimB'); pg.wait_for_timeout(900); shot(pg, 'd11_trim'); pg.click('#undo')
    # own structure, second in the list, then reload
    pg.fill('#ownN', 'My CTV'); pg.click('#own .big'); mouse(pg, ring(b, X, Y, 60)); n0 = pg.locator('.row').count(); before = saved(pg, 'mpelvis', 1); pg.click('#cmp'); ok('no outline to compare' in pg.inner_text('#res'), 'own structure says there is nothing to compare with'); pg.click('#cmp')
    pg.click('[data-ren] >> nth=1'); pg.fill('.row input', 'CTV high'); pg.keyboard.press('Enter'); ok('CTV high' in pg.inner_text('#panel'), 'rename'); pg.click('[data-eye] >> nth=0'); ok(pg.locator('[data-eye] >> nth=0').inner_text() == 'Show', 'hide')
    pg.reload(); ready(pg); after = saved(pg, 'mpelvis', 1); ok(n0 == 2 and pg.locator('.row').count() == 2 and before['sl'] == after['sl'] and pg.inner_text('#curName') == 'CTV high', 'reload brings everything back'); shot(pg, 'd12_reload')
    pg.click('[data-del] >> nth=1'); pg.click('[data-del] >> nth=1'); ok(pg.locator('.row').count() == 1, 'delete')
    z0 = pg.inner_text('#zv'); pg.mouse.move(b['x'] + X, b['y'] + Y); pg.mouse.wheel(0, 100); pg.wait_for_timeout(100); ok(int(pg.inner_text('#zv').split('/')[0]) == int(z0.split('/')[0]) - 1, 'wheel moves one slice')
    # a good contour of a real structure scores well: trace the site's own outline by hand
    pg.goto(URL + '?case=mpelvis&find=femoral_head_left' if any(o['key'] == 'femoral_head_left' for o in json.load(open(SITE + '/mpelvis_labels.json'))) else URL + '?case=mpelvis&find=prostate'); ready(pg); pg.wait_for_timeout(400); k, cx, cy, b = view(pg); zz = int(pg.inner_text('#zv').split('/')[0]) - 1; key = pg.evaluate("JSON.parse(localStorage.getItem('rtc|mpelvis')).list.at(-1).key")
    import base64, gzip, struct
    raw = gzip.decompress(base64.b64decode(''.join(open(f'{SITE}/{f}').read() for f in json.load(open(SITE + '/mpelvis_case.json'))['seg']))); nx, ny, nz = struct.unpack_from('<3h', raw, 42); off = int(struct.unpack_from('<f', raw, 108)[0]); lid = next(o['id'] for o in json.load(open(SITE + '/mpelvis_labels.json')) if o['key'] == key)
    pts = pg.evaluate("([m, W, H]) => CG.resample(CG.fromMask(Uint8Array.from(m), W, H, 1, 1).sort((a, b) => Math.abs(CG.area(b)) - Math.abs(CG.area(a)))[0], 1.2, true)", [[1 if raw[off + zz * nx * ny + (ny - 1 - r) * nx + nx - 1 - cc] == lid else 0 for r in range(ny) for cc in range(nx)], nx, ny])
    P = [(b['x'] + b['width'] / 2 + (x - cx) * k + random.uniform(-1, 1), b['y'] + b['height'] / 2 + (y - cy) * k + random.uniform(-1, 1)) for x, y in pts]; mouse(pg, P + P[:2]); pg.click('#cmp'); t = pg.inner_text('#res'); shot(pg, 'd13_trace'); print('     ' + key + ': ' + t.replace('\n', ' | ')); ok(int(t.split('%')[0].split()[-1]) >= 95, 'tracing the outline by hand scores 95% or more')
    pg.click('#undo'); k, cx, cy, b = view(pg); mouse(pg, [(b['x'] + b['width'] / 2 + (x + 6 - cx) * k, b['y'] + b['height'] / 2 + (y - cy) * k) for x, y in pts + pts[:2]]); print('     moved 6 mm to screen right: ' + pg.inner_text('.adv')); ok("too far to the patient's left" in pg.inner_text('.adv'), 'advice names the side'); shot(pg, 'd14_shifted')
    # old practice-mode masks still load
    pg.goto(URL + '?case=mpelvis'); pg.evaluate("""([W, H]) => { localStorage.clear(); localStorage.setItem('rtv-auth', '1'); const m = new Uint8Array(W * H); for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) if (Math.hypot(c + .5 - 180, r + .5 - 120) < 20) m[c + r * W] = 1; const out = []; let v = 0, n = 0; for (const x of m) { if (x === v) n++; else { out.push(n); v = x; n = 1; } } out.push(n); localStorage.setItem('rtv-ctr|mpelvis|prostate', JSON.stringify({ m: { 100: out }, i: [] })); }""", [nx, ny]); pg.evaluate("window.onpagehide = null"); pg.reload(); ready(pg); s = saved(pg, 'mpelvis')['sl']; ok('100' in s and abs(s['100']['a'] / (math.pi * 400) - 1) < 0.02, 'contours from the old practice mode load as smooth curves'); shot(pg, 'd15_old')
    pg.goto(URL + '?case=wspine'); pg.wait_for_timeout(700); ok('sagittal slices' in pg.inner_text('#load'), 'sagittal-only scan explains itself'); shot(pg, 'd16_sag'); c.close()
    # ---- fingers, phone
    for h in (844, 664):
        c = ctx(390, h, True); pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(URL + '?case=mpelvis&find=urinary_bladder_male'); ready(pg); one_screen(pg, f'390x{h}'); T = Touch(pg); k, cx, cy, b = view(pg); X, Y = b['width'] / 2, b['height'] / 2; z = str(int(pg.inner_text('#zv').split('/')[0]) - 1); A = lambda: saved(pg, 'mpelvis')['sl'].get(z, {'a': 0, 'n': 0}); shot(pg, f'm{h}_start')
        for r in (30, 80): T.draw(ring(b, X, Y, r)); e = 100 * (A()['a'] * k * k / (math.pi * r * r) - 1); ok(abs(e) < 2, f'finger circle, radius {r} px: area error {e:.2f}%'); (r == 30) and pg.tap('#undo')
        a0 = A()['a']; T.two((b['x'] + X - 40, b['y'] + Y), (b['x'] + X + 40, b['y'] + Y), (b['x'] + X - 110, b['y'] + Y), (b['x'] + X + 110, b['y'] + Y)); k2 = view(pg)[0]; ok(2.2 < k2 / k < 3.2 and abs(A()['a'] - a0) < 0.1 and A()['n'] == 1, f'pinch zooms {k2 / k:.1f} times and draws nothing'); shot(pg, f'm{h}_zoom'); pg.tap('#zf')
        k, cx, cy, b = view(pg); q = pg.locator('#strip').bounding_box(); T.draw([(q['x'] + q['width'] * (0.4 + i / 40), q['y'] + 20) for i in range(9)]); ok(pg.inner_text('#zv').split('/')[0].strip() != str(int(z) + 1), 'dragging the slice bar changes slice')
        pg.tap('[data-t=nudge]'); pg.tap('#cmp'); one_screen(pg, f'390x{h} comparing'); shot(pg, f'm{h}_compare'); pg.tap('#curBtn'); shot(pg, f'm{h}_panel'); c.close()
    # an MRI with a chosen sequence, and the thin PET-CT
    c = ctx(390, 664, True); pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(URL + '?case=lmri&find=psoas_left'); ready(pg); shot(pg, 'm_mri'); pg.select_option('#phase', '0'); pg.wait_for_timeout(4000); ok(pg.locator('#hint').is_hidden() or 'did not' not in pg.inner_text('#hint'), 'MRI sequence changes'); c.close(); br.close()
ok(not errs, 'no page errors ' + str(errs[:3])); print('FAILED: %d' % len(bad) if bad else 'PASSED'); sys.exit(1 if bad else 0)
