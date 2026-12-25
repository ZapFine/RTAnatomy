/* Contour view: draw smooth contours on any axial scan and compare them with the site's teaching outline. The maths is in contour-geom.js.
   Positions are in millimetres on the axial picture (radiological: the patient's right is on the left). */
{
  const G = CG, $ = (s) => document.querySelector(s), QP = new URLSearchParams(location.search);
  const PHASES = { rmri: ['Axial T2', 'Sagittal T2', 'Coronal T2'], mmri: ['Axial T2', 'Sagittal T2', 'Coronal T2'], pmri: ['T2', 'ADC', 'DWI (b 1400)'], gmri: ['T2', 'ADC', 'DWI (b 800)'], brain: ['T1', 'T1 + contrast', 'T2', 'FLAIR'], liver: ['Plain', 'Arterial', 'Portal venous'], lmri: ['Sag T2', 'Sag T1', 'Sag T2 fat-sat', 'Axial T2'], cmri2: ['Sag T2', 'Sag T1', 'Sag STIR', 'T1 + contrast', 'Axial T2', '3D T2'], lmri2: ['T2 (3D)', 'T1', 'STIR', 'T1 + contrast', 'Axial T2', 'Axial T1'] };   // names as in viewer.html
  const PHASE0 = { brain: 1, liver: 1, lmri: 3, cmri2: 4, lmri2: 0 };   // the sequence that is sharpest on axial slices
  const SAG_ONLY = ['wspine'];
  const WINS = { ct: [['Soft tissue', -160, 240], ['Bone', -450, 1050], ['Lung', -1350, 150]], mr: [['Standard', 0, 255], ['High contrast', 25, 190], ['Bright', 0, 150]] };
  const COLS = ['#f472b6', '#22d3ee', '#a78bfa', '#a3e635', '#fb7185', '#facc15', '#2dd4bf', '#fdba74'];
  const HINT = { draw: 'Draw round the structure in one stroke. To correct an edge, draw across it and back.', points: 'Tap points round the edge. Tap the first point, or Join up, to finish.', nudge: 'Push the edge with the circle, from inside or outside.', cut: 'Draw a loop round what you want to cut away, or a line across to slice a piece off.', erase: 'Rub out with the circle.', move: 'Drag an outline to move it.' };
  let CASES = [], NOTES = {}, C = null, V = null, L = [], byKey = {}, z = 0, win = 0, tool = 'draw', dia = 14, cmp = false, loadNo = 0;
  let list = [], cur = null, nextId = 1, imported = [], past = [], future = [], refZ = null, keysZ = [];
  let zoom = 1, cx = 0, cy = 0, act = null, poly = null, hover = null, penSeen = false, dirty = false;
  const ptrs = new Map(); let pinch = null, waitUp = false;
  const cv = $('#cv'), ctx = cv.getContext('2d'), pic = document.createElement('canvas'), pctx = pic.getContext('2d'); let picKey = '';
  const wide = matchMedia('(min-width:960px)');

  // ---------- loading (same files as the viewer): base64 text, gzip, NIfTI ----------
  async function get(urls, say) {
    let got = 0; const parts = [];
    for (const u of [].concat(urls)) { const r = await fetch(u); if (!r.ok) throw new Error('missing ' + u); const rd = r.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; if (say) say(got); } }
    const bin = atob(new TextDecoder().decode(await new Blob(parts).arrayBuffer()).replace(/\s+/g, '')), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const buf = await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), dv = new DataView(buf), le = dv.getInt32(0, true) === 348;
    const dim = [1, 2, 3].map((i) => dv.getInt16(40 + i * 2, le)), type = dv.getInt16(70, le), pix = [1, 2, 3].map((i) => dv.getFloat32(76 + i * 4, le)), off = Math.round(dv.getFloat32(108, le)), n = dim[0] * dim[1] * dim[2];
    return { dim, pix, data: type === 4 ? new Int16Array(buf.slice(off, off + n * 2)) : new Uint8Array(buf.slice(off, off + n)) };
  }
  const mb = (a, b) => 'Loading the scan… ' + ((a + b) / 1e6).toFixed(0) + ' MB';
  async function openScan(id, want) {
    const me = ++loadNo, meta = CASES.find((c) => c.id === id) || CASES[0], ld = $('#load'); flush(); closePanels();
    C = meta; V = null; L = []; list = []; cur = null; past = []; future = []; poly = null; act = null; refZ = null; keysZ = []; setCompare(false); $('#scan').value = meta.id; $('#back').href = 'viewer.html?mode=explore&case=' + meta.id;
    try { history.replaceState(null, '', 'contour.html?case=' + meta.id); localStorage.setItem('rtv-case', meta.id); } catch (e) {}
    ld.hidden = false; ld.textContent = 'Loading the scan…'; ui();
    if (SAG_ONLY.includes(meta.id)) { ld.innerHTML = '<div><p><b>Contouring is not available on this scan.</b></p><p>Contours are drawn on axial slices. This scan was taken as sagittal slices about 3 to 4 mm apart, so its axial view is too blurred to draw on.</p><p>Choose another scan at the top, for example Lumbar spine MRI, which has axial T2 slices.</p></div>'; return; }
    try {
      const info = await fetch(meta.id + '_case.json').then((r) => r.json()), labs = await fetch(info.labels).then((r) => r.json());
      const p0 = PHASE0[meta.id] || 0, ph = info.phases ? info.phases[p0] : info; let a = 0, b = 0; const tell = () => { if (me === loadNo) ld.textContent = mb(a, b); };
      const ct = await get(ph.ct, (n) => { a = n; tell(); }); if (me !== loadNo) return; const sg = await get(ph.seg, (n) => { b = n; tell(); }); if (me !== loadNo) return;
      V = { info, ct: ct.data, sg: sg.data, nx: ct.dim[0], ny: ct.dim[1], nz: ct.dim[2], sx: ct.pix[0], sy: ct.pix[1], sz: ct.pix[2], lut: info.lut || null, mr: !!info.mr, phase: p0, segKey: String(ph.seg), cache: { [p0]: ct.data } };
      L = labs.filter((o) => o.id !== 255); byKey = Object.fromEntries(L.map((o) => [o.key, o])); picKey = '';
      win = /^(c|t|l)spine$/.test(meta.id) ? 1 : 0; $('#win').innerHTML = WINS[V.mr ? 'mr' : 'ct'].map((w, i) => '<option value="' + i + '">' + w[0] + '</option>').join(''); $('#win').value = win;
      $('#phase').hidden = !info.phases; $('#phase').innerHTML = info.phases ? info.phases.map((_, i) => '<option value="' + i + '">' + esc((PHASES[meta.id] || [])[i] || 'Series ' + (i + 1)) + '</option>').join('') : ''; $('#phase').value = p0;
      z = V.nz >> 1; fit(); loadSaved(); ld.hidden = true;
      if (want && byKey[want]) start(want); else if (cur) { choose(cur.id, true); say('Your saved contours are back.'); } else { ui(); openPanel('panel'); }
    } catch (e) { if (me !== loadNo) return; V = null; ld.innerHTML = '<div><p>This scan did not load. Check your connection.</p><button type="button" id="again" style="padding:10px 16px">Try again</button></div>'; $('#again').onclick = () => openScan(id, want); }
  }
  async function setPhase(i) {
    if (!V || !V.info.phases) return; const me = V, ph = V.info.phases[i];
    try { if (!V.cache[i]) { say('Loading ' + $('#phase').selectedOptions[0].textContent + '…', 60000); V.cache[i] = (await get(ph.ct)).data; }
      if (me !== V) return; let sg = V.sg; if (String(ph.seg) !== V.segKey) sg = (await get(ph.seg)).data; if (me !== V) return; V.ct = V.cache[i]; V.sg = sg; V.segKey = String(ph.seg); V.phase = i; picKey = ''; if (cur) prepRef(); hush(); redraw(); score();
    } catch (e) { $('#phase').value = V.phase; say('That sequence did not load.'); }
  }

  // ---------- the site's outline ----------
  const maskAt = (zz, test) => { const { nx, ny, sg } = V, m = new Uint8Array(nx * ny), b = zz * nx * ny; for (let r = 0; r < ny; r++) { const row = b + (ny - 1 - r) * nx + nx - 1; for (let c = 0; c < nx; c++) if (test[sg[row - c]]) m[c + r * nx] = 1; } return m; };
  function prepRef() {   // which slices the outline is on, and five good ones to contour
    refZ = null; keysZ = []; if (!cur || !cur.key || !byKey[cur.key]) return; const id = byKey[cur.key].id, n = V.nx * V.ny, on = [], cnt = new Uint32Array(V.nz);
    for (let k = 0; k < V.nz; k++) { let c = 0; for (let i = k * n, e = i + n; i < e; i++) if (V.sg[i] === id) c++; cnt[k] = c; if (c) on.push(k); }
    const test = new Uint8Array(256); test[id] = 1; refZ = { on, test, cnt, m: new Map() }; if (!on.length) return;
    const top = Math.max(...on.map((k) => cnt[k])), good = on.filter((k) => cnt[k] >= Math.min(30, top / 4)), lo = good[0], hi = good[good.length - 1], N = Math.min(5, good.length);
    for (let i = 0; i < N; i++) { const t = lo + (hi - lo) * (N === 1 ? 0.5 : 0.1 + 0.8 * i / (N - 1)), b = good.reduce((p, q) => (Math.abs(q - t) < Math.abs(p - t) ? q : p)); if (!keysZ.includes(b)) keysZ.push(b); }
  }
  function refAt(k) { let e = refZ.m.get(k); if (!e) { const m = maskAt(k, refZ.test); e = { m, r: G.fromMask(m, V.nx, V.ny, V.sx, V.sy), sc: null }; refZ.m.set(k, e); } return e; }
  const scoreAt = (k) => { const e = refAt(k), S = ringsAt(cur, k); if (!e.sc || e.sc.S !== S) e.sc = { S, v: G.compare(S, e.m, e.r, V.nx, V.ny, V.sx, V.sy) }; return e.sc.v; };

  // ---------- structures and saving ('rtc|scan' is the list, 'rtc|scan|n' one structure's slices) ----------
  const NONE = []; const ringsAt = (s, k) => { const e = s && s.sl.get(k); return e ? e.r : NONE; };
  const store = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); return true; } catch (e) { say('This device could not save your contours: its storage is full or switched off. Delete a structure you no longer need.', 8000); return false; } };
  const saveList = () => store('rtc|' + C.id, JSON.stringify({ v: 1, cur: cur && cur.id, z, next: nextId, imp: imported, list: list.map(({ id, name, col, key, hide }) => ({ id, name, col, key, hide: hide ? 1 : 0 })) }));
  const saveOne = (s) => { const o = {}; s.sl.forEach((e, k) => (o[k] = (e.i ? '~' : '') + G.pack(e.r))); store('rtc|' + C.id + '|' + s.id, JSON.stringify(o)); };
  function flush() { if (C && V && list.length) saveList(); }
  function loadSaved() {
    list = []; cur = null; nextId = 1; imported = [];
    try { const o = JSON.parse(localStorage.getItem('rtc|' + C.id) || 'null'); if (o) { nextId = o.next || 1; imported = o.imp || [];
      for (const m of o.list || []) { const s = { ...m, hide: !!m.hide, sl: new Map() }; try { const d = JSON.parse(localStorage.getItem('rtc|' + C.id + '|' + m.id) || '{}'); for (const k in d) if (+k < V.nz) { const r = G.unpack(d[k].replace('~', '')); if (r.length) s.sl.set(+k, { r, i: d[k][0] === '~' }); } } catch (e) {} list.push(s); }
      cur = list.find((s) => s.id === o.cur) || list[0] || null; if (o.z != null && o.z < V.nz) z = o.z; } } catch (e) {}
    // contours saved by the older practice mode (blocky masks): bring each one in once, as smooth curves
    try { const pre = 'rtv-ctr|' + C.id + '|', n = V.nx * V.ny; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (!k || !k.startsWith(pre)) continue; const key = k.slice(pre.length); if (imported.includes(key) || !byKey[key]) continue;
      const o = JSON.parse(localStorage.getItem(k) || '{}'), sl = new Map(); for (const q in o.m || {}) { const m = new Uint8Array(n); let a = 0, v = 0; for (const t of o.m[q]) { if (v) m.fill(1, a, a + t); a += t; v ^= 1; } if (a !== n || +q >= V.nz) continue; const r = G.fromMask(m, V.nx, V.ny, V.sx, V.sy).filter((R) => Math.abs(G.area(R)) > 0.3); if (r.length) sl.set(+q, { r, i: (o.i || []).map(Number).includes(+q) }); }
      imported.push(key); if (!sl.size) continue; let s = list.find((x) => x.key === key); if (s && s.sl.size) continue; if (!s) { s = make(nameOf(byKey[key]), null, key); } s.sl = sl; saveOne(s); cur = cur || s; } if (imported.length) saveList(); } catch (e) {}
  }
  const nameOf = (o) => o.name.replace(/ \(.*\)/, '');
  function make(name, col, key) { const s = { id: nextId++, name, col: col || COLS.find((c) => !list.some((x) => x.col === c)) || COLS[nextId % COLS.length], key: key || null, hide: false, sl: new Map() }; list.push(s); return s; }
  function start(key) { let s = list.find((x) => x.key === key); if (!s) { s = make(nameOf(byKey[key]), null, key); choose(s.id, true); } else choose(s.id, true); if (!s.sl.size) say(keysZ.length > 1 ? 'Amber marks on the slice bar are good slices to contour. Draw on a few, then tap Interpolate.' : HINT.draw, 7000); }
  function choose(id, go) {
    cur = list.find((s) => s.id === id) || null; poly = null; if (!cur) { ui(); return; } cur.hide = false; setCompare(false); prepRef(); if (!wide.matches) closePanels();
    if (go) { const have = [...cur.sl.keys()].sort((a, b) => a - b); if (have.length) { if (!have.includes(z)) z = have[have.length >> 1]; frame(G.bbox(ringsAt(cur, z))); } else if (keysZ.length) { z = keysZ[keysZ.length >> 1]; const r = refAt(z).r; if (r.length) { const b = G.bbox(r); frame(b); setDia(Math.max(3, Math.min(16, Math.round(Math.min(b[2] - b[0], b[3] - b[1]) * 0.6)))); } } }
    saveList(); ui();
  }

  // ---------- changes, undo and redo ----------
  function commit(ch, s) {   // ch: list of [slice, rings, interpolated]
    s = s || cur; const e = { id: s.id, ch: ch.map(([k, r, i]) => ({ k, a: s.sl.get(k) || null, b: r && r.length ? { r, i: !!i } : null })) }; e.ch.forEach((c) => put(s, c.k, c.b)); past.push(e); if (past.length > 100) past.shift(); future = []; saveOne(s); ui();
  }
  const put = (s, k, v) => (v ? s.sl.set(k, v) : s.sl.delete(k));
  function step(from, to, side) {
    if (poly && from === past) { poly.pop(); if (!poly.length) poly = null; ui(); return; }
    const e = from.pop(); if (!e) return; const s = list.find((x) => x.id === e.id); if (!s) { step(from, to, side); return; } e.ch.forEach((c) => put(s, c.k, c[side])); to.push(e); if (cur !== s) { cur = s; prepRef(); } if (!e.ch.some((c) => c.k === z)) z = e.ch[0].k; saveOne(s); saveList(); ui();
  }

  // ---------- view ----------
  const size = () => [cv.clientWidth || 1, cv.clientHeight || 1], W = () => V.nx * V.sx, H = () => V.ny * V.sy;
  const base = () => { const [w, h] = size(); return Math.min(w / W(), h / H()) * 0.98; }, K = () => base() * zoom;
  const toS = (p) => { const [w, h] = size(), k = K(); return [w / 2 + (p[0] - cx) * k, h / 2 + (p[1] - cy) * k]; };
  const toM = (x, y) => { const [w, h] = size(), k = K(); return [cx + (x - w / 2) / k, cy + (y - h / 2) / k]; };
  const evM = (e) => { const b = cv.getBoundingClientRect(); return toM(e.clientX - b.left, e.clientY - b.top); };
  function clampView() { zoom = Math.max(1, Math.min(16, zoom)); if (zoom === 1) { cx = W() / 2; cy = H() / 2; } cx = Math.max(0, Math.min(W(), cx)); cy = Math.max(0, Math.min(H(), cy)); }
  function fit() { zoom = 1; clampView(); redraw(); }
  function frame(b) { const [w, h] = size(), need = Math.max(b[2] - b[0], b[3] - b[1], 40) * 1.9; zoom = Math.max(1, Math.min(6, Math.min(w, h) / need / base())); cx = (b[0] + b[2]) / 2; cy = (b[1] + b[3]) / 2; clampView(); redraw(); }
  function zoomAt(f, x, y) { const p = toM(x, y); zoom *= f; clampView(); if (zoom > 1) { const q = toM(x, y); cx += p[0] - q[0]; cy += p[1] - q[1]; clampView(); } redraw(); }
  function setSlice(k) { if (!V) return; k = Math.max(0, Math.min(V.nz - 1, Math.round(k))); if (k === z) return; if (act) cancelAct(); z = k; poly = null; ui(); }
  function redraw() { if (dirty) return; dirty = true; requestAnimationFrame(() => { dirty = false; draw(); }); }

  function picture() {
    const key = [C.id, V.phase, z, win].join(); if (key === picKey) return; picKey = key; const { nx, ny, ct, lut } = V, w = WINS[V.mr ? 'mr' : 'ct'][win], f = 255 / (w[2] - w[1]); pic.width = nx; pic.height = ny;
    const img = pctx.createImageData(nx, ny), d = new Uint32Array(img.data.buffer), g = lut && lut.map((h) => Math.max(0, Math.min(255, (h - w[1]) * f)));
    for (let r = 0, k = 0; r < ny; r++) { const row = z * nx * ny + (ny - 1 - r) * nx + nx - 1; for (let c = 0; c < nx; c++, k++) { const v = ct[row - c], a = (g ? g[v] : Math.max(0, Math.min(255, (v - w[1]) * f))) | 0; d[k] = 0xff000000 | a << 16 | a << 8 | a; } }
    pctx.putImageData(img, 0, 0);
  }
  // a closed ring as one smooth curve: it passes through the middle of each side, bending at each point (points are 0.2 to 1 mm apart)
  function path(S) { ctx.beginPath(); for (const R of S) { const P = R.map(toS), n = P.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], s = m(P[n - 1], P[0]); ctx.moveTo(s[0], s[1]); for (let i = 0; i < n; i++) { const e = m(P[i], P[(i + 1) % n]); ctx.quadraticCurveTo(P[i][0], P[i][1], e[0], e[1]); } ctx.closePath(); } }
  function open(P) { ctx.beginPath(); const S = P.map(toS); if (!S.length) return; ctx.moveTo(S[0][0], S[0][1]); for (let i = 1; i + 1 < S.length; i++) ctx.quadraticCurveTo(S[i][0], S[i][1], (S[i][0] + S[i + 1][0]) / 2, (S[i][1] + S[i + 1][1]) / 2); const e = S[S.length - 1]; ctx.lineTo(e[0], e[1]); }
  function line(col, w, dash) { ctx.setLineDash(dash || []); ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineWidth = w + 1.6; ctx.stroke(); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke(); ctx.setLineDash([]); }
  function draw() {
    const [w, h] = size(), dpr = window.devicePixelRatio || 1; if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, w, h); if (!V) { strip(); return; }
    picture(); const o = toS([0, 0]), k = K(); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(pic, o[0], o[1], W() * k, H() * k); ctx.lineJoin = ctx.lineCap = 'round'; cv.dataset.view = [k, cx, cy].map((v) => v.toFixed(5)).join();   // read by tools/test_contour.py
    for (const s of list) if (s !== cur && !s.hide) { const r = ringsAt(s, z); if (r.length) { path(r); ctx.globalAlpha = 0.75; line(s.col, 1.1); ctx.globalAlpha = 1; } }
    if (cur) {
      const e = cur.sl.get(z), S = act && act.S ? act.S : e ? e.r : NONE;
      if (cmp && refZ) { const R = refAt(z).r; if (!act) { path(G.bool(S, R, 'cut')); ctx.fillStyle = 'rgba(251,146,60,.42)'; ctx.fill('evenodd'); path(G.bool(R, S, 'cut')); ctx.fillStyle = 'rgba(59,130,246,.45)'; ctx.fill('evenodd'); } if (R.length) { path(R); line('#ffffff', 1.4, [6, 4]); } }
      if (S.length && !cur.hide) { path(S); if (!cmp) { ctx.globalAlpha = 0.12; ctx.fillStyle = cur.col; ctx.fill('evenodd'); ctx.globalAlpha = 1; } line(cur.col, 1.7, e && e.i && !act ? [5, 3] : null); }
      if (act && act.P && act.P.length > 1) { open(act.P); line(act.t === 'cut' ? '#fb923c' : cur.col, 1.7, act.t === 'cut' ? [6, 4] : null); }
      if (poly) { const Q = poly.length > 2 ? G.throughPoints(poly, 1.5 / k) : null; if (Q && Q.length) { path(Q); ctx.globalAlpha = 0.85; line(cur.col, 1.5); ctx.globalAlpha = 1; } else { open(poly); line(cur.col, 1.5); } poly.forEach((p, i) => { const s = toS(p); ctx.beginPath(); ctx.arc(s[0], s[1], i ? 4 : 7, 0, 7); ctx.fillStyle = i ? cur.col : 'rgba(255,255,255,.25)'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = i ? 1 : 2; ctx.stroke(); }); }
    }
    if (hover && (tool === 'nudge' || tool === 'erase')) { const s = toS(hover); ctx.beginPath(); ctx.arc(s[0], s[1], dia / 2 * k, 0, 7); line(tool === 'erase' ? '#fb923c' : '#fff', 1.3); }
    ctx.fillStyle = '#aab1bd'; ctx.font = '600 12px "Inter Tight",system-ui,sans-serif'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.fillText('R', 6, h / 2); ctx.textAlign = 'right'; ctx.fillText('L', w - 6, h / 2);
    // 1, 2 or 5 cm ruler
    const cm = [1, 2, 5, 10].find((c) => c * 10 * k > 34) || 10, x = w - 10, y = h - 9; ctx.beginPath(); ctx.moveTo(x - cm * 10 * k, y); ctx.lineTo(x, y); line('#aab1bd', 1.4); ctx.textBaseline = 'bottom'; ctx.fillText(cm + ' cm', x, y - 4); strip();
  }
  function strip() {
    const c = $('#strip'), w = c.clientWidth, h = c.clientHeight, dpr = window.devicePixelRatio || 1; if (!w) return; c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); const x = c.getContext('2d'); x.scale(dpr, dpr); x.fillStyle = '#22262e'; x.beginPath(); x.roundRect(0, h / 2 - 7, w, 14, 7); x.fill(); if (!V) return;
    const n = V.nz, X = (k) => 6 + k / Math.max(1, n - 1) * (w - 12), bw = Math.max(1.5, (w - 12) / n);
    if (cmp && refZ && refZ.on.length) { x.fillStyle = 'rgba(255,255,255,.28)'; x.fillRect(X(refZ.on[0]), h / 2 + 8, X(refZ.on[refZ.on.length - 1]) - X(refZ.on[0]) + bw, 3); }
    if (cur) cur.sl.forEach((e, k) => { x.globalAlpha = e.i ? 0.45 : 1; x.fillStyle = cur.col; const t = e.i ? 4 : 7; x.fillRect(X(k) - bw / 2, h / 2 - t, bw, t * 2); }); x.globalAlpha = 1;
    x.fillStyle = '#ffb703'; for (const k of keysZ) { const q = X(k); x.beginPath(); x.moveTo(q - 4, 3); x.lineTo(q + 4, 3); x.lineTo(q, 10); x.fill(); }
    x.fillStyle = '#fff'; x.beginPath(); x.roundRect(X(z) - 2, 6, 4, h - 12, 2); x.fill(); x.strokeStyle = '#0c0d10'; x.lineWidth = 1; x.stroke(); c.setAttribute('aria-valuemin', 1); c.setAttribute('aria-valuemax', n); c.setAttribute('aria-valuenow', z + 1);
  }

  // ---------- drawing ----------
  const mm = () => 1 / K();   // millimetres in one screen pixel
  function cancelAct() { act = null; redraw(); }
  function down(e, p) {
    if (!cur) { say('Choose a structure first.'); openPanel('panel'); return; }
    const S = ringsAt(cur, z), touch = e.pointerType === 'touch'; cur.hide = false; hush();
    if (tool === 'points') {
      const near = (q, d) => Math.hypot(q[0] - p[0], q[1] - p[1]) < d * mm(); let i = poly ? poly.findIndex((q) => near(q, touch ? 20 : 11)) : -1; const fresh = i < 0; if (fresh) { poly = poly || []; poly.push(p); i = poly.length - 1; } act = { t: 'points', i, p0: p, fresh, moved: false };
    } else if (tool === 'draw' || tool === 'cut') act = { t: tool, P: [p], touch };
    else if (tool === 'move') { if (!S.length) { say('Nothing to move on this slice.'); return; } const isl = G.islands(S); let g = null, d = 1e9; for (const q of isl) { const k = G.inside(q, p[0], p[1]) ? 0 : G.distTo(q, p[0], p[1]); if (k < d) { d = k; g = q; } } if (d > 30 * mm()) { say('Drag from on or near an outline.'); return; } act = { t: 'move', g, rest: isl.filter((q) => q !== g).flat(), p0: p, S }; }
    else { hover = p; if (!S.length) { say(tool === 'nudge' ? 'Draw a contour first, then nudge its edge.' : 'Nothing to rub out on this slice.'); redraw(); return; } act = { t: tool, last: p, S, S0: S }; brush(p, true); }
    redraw();
  }
  function brush(p, first) {
    const r = dia / 2, a = act.last, d = Math.hypot(p[0] - a[0], p[1] - a[1]);
    if (act.t === 'erase') { if (first || d > Math.max(0.3, r / 12)) { act.S = G.bool(act.S, [G.capsule(a, p, r)], 'cut'); act.last = p; } return; }
    const n = Math.max(1, Math.ceil(d / (r / 4))); for (let i = 1; i <= n; i++) act.S = G.push(act.S, [a[0] + (p[0] - a[0]) * i / n, a[1] + (p[1] - a[1]) * i / n], r); act.last = p;
  }
  function move(e, pts) {
    const p = pts[pts.length - 1], a = act; if (!a) return;
    if (a.P) { for (const q of pts) { const l = a.P[a.P.length - 1]; if (Math.hypot(q[0] - l[0], q[1] - l[1]) > 0.7 * mm()) a.P.push(q); } }
    else if (a.t === 'points') { if (Math.hypot(p[0] - a.p0[0], p[1] - a.p0[1]) > 5 * mm()) a.moved = true; if (a.moved || a.fresh) poly[a.i] = p; }
    else if (a.t === 'move') { const dx = p[0] - a.p0[0], dy = p[1] - a.p0[1]; a.S = a.rest.concat(a.g.map((R) => R.map((q) => [q[0] + dx, q[1] + dy]))); a.went = Math.hypot(dx, dy) > 0.1; }
    else for (const q of pts) brush(q);
    redraw();
  }
  function up() {
    const a = act; act = null; if (!a) return; const S = ringsAt(cur, z);
    if (a.t === 'points') { if (a.i === 0 && !a.fresh && !a.moved && poly.length > 2) finishPoints(); else ui(); return; }
    if (a.t === 'move') { if (a.went) commit([[z, a.rest.length ? G.tidy(a.S) : a.S]]); else redraw(); return; }
    if (a.t === 'nudge' || a.t === 'erase') { if (a.S !== a.S0) commit([[z, G.settle(a.t === 'nudge' ? G.tidy(a.S) : a.S)]]); else redraw(); return; }
    stroke(a.P, a.t, a.touch);
  }
  function stroke(P, t, touch) {
    const px = mm(), S = ringsAt(cur, z), len = G.lengthOf(P); if (P.length < 3 || len < 8 * px) { redraw(); return; }
    const gap = Math.hypot(P[0][0] - P[P.length - 1][0], P[0][1] - P[P.length - 1][1]), loopish = gap < Math.max(14 * px, len * 0.18), snap = (touch ? 14 : 8) * px;
    if (S.length && !loopish) { const r = G.reshape(S, P, px, snap); if (r && r.length) { commit([[z, r]]); return; } }
    const loop = G.closeStroke(P, px); if (!loop || !loop.length || G.totalArea(loop) < 0.5) { redraw(); return; }
    if (t === 'cut') { if (!S.length) { say('Nothing to cut on this slice.'); redraw(); return; } const r = G.bool(S, loop, 'cut'); if (Math.abs(G.totalArea(r) - G.totalArea(S)) < 0.3) { say('That loop did not touch your contour.'); redraw(); return; } commit([[z, r]]); return; }
    if (S.length) { const la = G.totalArea(loop), over = G.totalArea(G.bool(S, loop, 'both')); if (over > 0.97 * la) { const r = G.reshape(S, P, px, snap); if (r && r.length) { commit([[z, r]]); return; } if (la < 0.7 * G.totalArea(S)) { say('That loop is inside your contour. To make a hole, use Cut.', 5000); redraw(); return; } } }
    commit([[z, G.addLoop(S, loop)]]);
  }
  function finishPoints() { const P = poly; poly = null; if (!P || P.length < 3) { ui(); return; } const R = G.throughPoints(P, Math.max(0.2, Math.min(1, G.lengthOf(P, true) / 140))); if (R && R.length) commit([[z, G.addLoop(ringsAt(cur, z), R)]]); else ui(); }

  // pointers: one draws; two fingers zoom and move the picture (and take back the stroke they interrupted); once a pen is used, a finger only moves the picture
  const rel = (e) => { const b = cv.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
  cv.addEventListener('pointerdown', (e) => {
    if (!V) return; e.preventDefault(); try { cv.setPointerCapture(e.pointerId); } catch (x) {} if (!wide.matches) closePanels();
    if (e.pointerType === 'pen') { penSeen = true; for (const [id, q] of ptrs) if (q.touch) ptrs.delete(id); pinch = null; waitUp = false; }
    const q = { x: rel(e)[0], y: rel(e)[1], touch: e.pointerType === 'touch', pan: false }; if (q.touch && act && act.pen) return; ptrs.set(e.pointerId, q);
    if (q.touch && ptrs.size >= 2) { if (act && act.t === 'points' && act.fresh) { poly.pop(); if (!poly.length) poly = null; } act = null; hover = null; const [a, b] = [...ptrs.values()]; a.pan = b.pan = false; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; waitUp = true; redraw(); return; }
    if (waitUp) return;
    if (e.button === 1 || e.button === 2 || space || (q.touch && penSeen)) { q.pan = true; return; }
    if (e.button) return; down(e, evM(e)); if (act) { act.pid = e.pointerId; act.pen = e.pointerType === 'pen'; }
  });
  cv.addEventListener('pointermove', (e) => {
    if (!V) return; const q = ptrs.get(e.pointerId), [x, y] = rel(e);
    if (!q) { if (e.pointerType !== 'touch') { hover = evM(e); if (tool === 'nudge' || tool === 'erase') redraw(); } return; }
    const ox = q.x, oy = q.y; q.x = x; q.y = y;
    if (pinch && ptrs.size >= 2) { const [a, b] = [...ptrs.values()], d = Math.hypot(a.x - b.x, a.y - b.y), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2; cx -= (mx - pinch.x) / K(); cy -= (my - pinch.y) / K(); if (pinch.d > 10) zoomAt(d / pinch.d, mx, my); pinch = { d, x: mx, y: my }; clampView(); redraw(); return; }
    if (q.pan) { cx -= (x - ox) / K(); cy -= (y - oy) / K(); clampView(); redraw(); return; }
    if (!act || act.pid !== e.pointerId) return; const all = e.getCoalescedEvents ? e.getCoalescedEvents() : [], pts = (all.length ? all : [e]).map(evM); hover = pts[pts.length - 1]; move(e, pts);
  });
  const lift = (e) => { const had = ptrs.delete(e.pointerId); if (!had) return; if (ptrs.size < 2) pinch = null; if (!ptrs.size) waitUp = false; if (act && act.pid === e.pointerId) { if (e.type === 'pointercancel') cancelAct(); else up(); } if (e.pointerType === 'touch') { hover = null; redraw(); } };
  cv.addEventListener('pointerup', lift); cv.addEventListener('pointercancel', lift);
  cv.addEventListener('pointerleave', () => { if (!act) { hover = null; redraw(); } }); cv.addEventListener('contextmenu', (e) => e.preventDefault());
  let roll = 0, space = false;
  cv.addEventListener('wheel', (e) => { e.preventDefault(); if (!V || act) return; if (e.ctrlKey || e.metaKey) { const [x, y] = rel(e); zoomAt(Math.exp(-e.deltaY * (Math.abs(e.deltaY) < 30 ? 0.01 : 0.002)), x, y); return; } const d = e.deltaMode ? e.deltaY * 40 : e.deltaY; if (Math.abs(d) >= 80) { roll = 0; setSlice(z - Math.sign(d)); return; } roll += d; const n = Math.trunc(roll / 24); if (n) { roll -= n * 24; setSlice(z - n); } }, { passive: false });
  { const s = $('#strip'); let on = false; const go = (e) => { if (!V) return; const b = s.getBoundingClientRect(); let k = Math.round((e.clientX - b.left - 6) / (b.width - 12) * (V.nz - 1)); if (e.clientY - b.top < 14 || e.type === 'pointerdown') { const q = keysZ.find((t) => Math.abs(t - k) * (b.width - 12) / V.nz < 7); if (q != null) k = q; } setSlice(k); };
    s.addEventListener('pointerdown', (e) => { on = true; s.setPointerCapture(e.pointerId); go(e); }); s.addEventListener('pointermove', (e) => on && go(e)); s.addEventListener('pointerup', () => (on = false)); s.addEventListener('pointercancel', () => (on = false)); }

  // ---------- slice actions ----------
  function copyTo(d) { if (!cur) return; const e = cur.sl.get(z), t = z + d; if (!e) { say('Contour this slice first, then copy it.'); return; } if (t < 0 || t >= V.nz) return; const had = cur.sl.get(t); z = t; poly = null; commit([[t, e.r]]); say(had && !had.i ? 'Copied over the contour that was here. Undo brings it back.' : 'Copied. Now nudge the edge to fit this slice.'); }
  function interpolate() {
    if (!cur) return; const zs = [...cur.sl].filter(([, e]) => !e.i).map(([k]) => k).sort((a, b) => a - b), ch = []; if (zs.length < 2) { say('Contour at least two slices, with a gap between them, then tap Interpolate.', 5000); return; }
    say('Filling the gaps…', 60000); setTimeout(() => { for (let i = 0; i + 1 < zs.length; i++) { const a = zs[i], b = zs[i + 1]; if (b - a < 2) continue; const ks = []; for (let k = a + 1; k < b; k++) ks.push(k); G.between(ringsAt(cur, a), ringsAt(cur, b), ks.map((k) => (k - a) / (b - a))).forEach((r, j) => ch.push([ks[j], r, true])); } if (ch.length) { commit(ch); say('Filled ' + ch.length + ' slice' + (ch.length === 1 ? '' : 's') + ' (dashed). Scroll through and correct any that are off, then tap Interpolate again.', 6000); } else say('There are no gaps to fill.'); }, 30);
  }
  function everySlice(fn, done) { if (!cur || !cur.sl.size) { say('Draw a contour first.'); return; } closePanels(); say('Working…', 60000); setTimeout(() => { const ch = []; cur.sl.forEach((e, k) => { const r = fn(e.r, k); if (r !== e.r) ch.push([k, r, e.i]); }); if (ch.length) commit(ch); say(done(ch.length)); }, 30); }
  const slices = (n) => n + ' slice' + (n === 1 ? '' : 's');
  const solid = () => { const t = new Uint8Array(256); let n = 0; L.forEach((o) => { if (o.cat === 'Bones' || o.cat === 'Muscles') { t[o.id] = 1; n++; } }); return n ? t : null; };

  // ---------- compare ----------
  function setCompare(on) { cmp = on; $('#cmp').setAttribute('aria-pressed', String(on)); if (!on) { const r = $('#res'), was = !r.hidden; r.hidden = true; if (was) redraw(); } }
  const pct = (x) => Math.round(x * 100) + '%', mms = (x) => (x == null ? '' : ' · ' + x.toFixed(1) + ' mm');
  function advice(v, S) {
    if (!S.length) return v.B ? 'You have not contoured this slice, and the outline is on it.' : 'The outline is not on this slice either.';
    if (!v.B) return 'The outline does not reach this slice: you have gone too far ' + (z > refZ.on[refZ.on.length - 1] ? 'up' : z < refZ.on[0] ? 'down' : 'here') + '.';
    if (v.dice < 0.05) return 'Yours is in a different place from the outline. Look for the white dashes.';
    const N = ['at the front', 'at the back', "on the patient's right", "on the patient's left"]; let k = 0; v.side.forEach((s, i) => { if (Math.abs(s[0]) * (s[1] > 3) > Math.abs(v.side[k][0]) * (v.side[k][1] > 3)) k = i; }); const d = v.side[k][0], lim = Math.max(1, V.sx * 0.8);
    const r = v.A / v.B, one = v.side.filter((s) => s[1] > 3); if (one.length > 2 && one.every((s) => s[0] > lim)) return 'Yours is too big all the way round, by about ' + (one.reduce((a, s) => a + s[0], 0) / one.length).toFixed(0) + ' mm.'; if (one.length > 2 && one.every((s) => s[0] < -lim)) return 'Yours is too small all the way round, by about ' + (-one.reduce((a, s) => a + s[0], 0) / one.length).toFixed(0) + ' mm.';
    if (Math.abs(d) < lim) return r > 1.25 ? 'The edges are close, but you have included extra area (orange).' : r < 0.8 ? 'The edges are close, but you have missed some area (blue).' : v.dice > 0.85 ? 'Very close to the outline all the way round.' : 'Close. Look at the orange (extra) and blue (missed) areas.';
    for (const [a, b, t, u] of [[2, 3, "the patient's left", "the patient's right"], [0, 1, 'the back', 'the front']]) { const p = v.side[a], q = v.side[b]; if (p[1] > 3 && q[1] > 3 && p[0] * q[0] < 0 && Math.min(Math.abs(p[0]), Math.abs(q[0])) > lim && Math.max(Math.abs(p[0]), Math.abs(q[0])) >= Math.abs(d) - 0.5) return 'The whole contour sits about ' + ((Math.abs(p[0]) + Math.abs(q[0])) / 2).toFixed(0) + ' mm too far to ' + (q[0] > 0 ? t : u) + '.'; }
    return 'The biggest difference is ' + N[k] + ': yours is about ' + Math.abs(d).toFixed(0) + ' mm too far ' + (d > 0 ? 'out' : 'in') + '.';
  }
  function score() {
    if (!cmp || !cur) return; const el = $('#res'), was = el.hidden; el.hidden = false;
    if (!cur.key) { el.innerHTML = '<p>This is your own structure, so there is no outline to compare it with.</p>'; if (was) redraw(); return; }
    if (!refZ || !refZ.on.length) { el.innerHTML = '<p>There is no outline of this structure on this scan.</p>'; if (was) redraw(); return; }
    const v = scoreAt(z), S = ringsAt(cur, z); let A = 0, B = 0, I = 0, sum = 0, n = 0; cur.sl.forEach((_, k) => { const q = scoreAt(k); A += q.A; B += q.B; I += q.I; sum += q.sum; n += q.n; });
    const miss = refZ.on.filter((k) => !cur.sl.has(k)).length;
    el.innerHTML = '<p class="sc"><span>This slice <b>' + (S.length && v.B ? pct(v.dice) : '–') + '</b>' + (S.length && v.B ? mms(v.msd) : '') + '</span><span>Your ' + slices(cur.sl.size) + ' <b>' + (cur.sl.size ? pct(A + B ? 2 * I / (A + B) : 0) : '–') + '</b>' + (n ? mms(sum / n) : '') + '</span></p><p class="adv">' + esc(advice(v, S)) + (miss && cur.sl.size ? ' <span style="font-weight:400;color:var(--mut)">' + slices(miss) + ' of the outline not contoured.</span>' : '') + '</p>' +
      '<p><small>Overlap (Dice) and average gap. <span style="white-space:nowrap"><i class="k" style="background:#fb923c"></i>extra</span> <span style="white-space:nowrap"><i class="k" style="background:#3b82f6"></i>missed.</span> White dashes: teaching outline, not checked by a consultant.</small></p>'; if (was) redraw();
  }

  // ---------- panels ----------
  function openPanel(id) { const p = $('#' + id); if (id === 'panel') { $('#more').hidden = true; drawPanel(); if (wide.matches) return; } else { $('#panel').hidden = !wide.matches; drawMore(); } p.hidden = false; p.scrollTop = 0; mark(); }
  function closePanels() { $('#more').hidden = true; if (!wide.matches) $('#panel').hidden = true; mark(); }
  function mark() { $('#curBtn').setAttribute('aria-expanded', String(!$('#panel').hidden)); $('#moreBtn').setAttribute('aria-expanded', String(!$('#more').hidden)); }
  const groups = () => { const g = [['Organs at risk', []], ['Lymph node regions and spaces', []], ['Vessels', []], ['Bones and muscles', []], ['Other structures', []]]; for (const o of L) { const c = o.cat; g[c === 'Lymph nodes' || c === 'Spaces' ? 1 : c === 'Organs' || /femoral_head|spinal_cord|cauda|conus|brainstem|thecal|optic|chiasm/.test(o.key) ? 0 : c === 'Vessels' ? 2 : c === 'Bones' || c === 'Muscles' ? 3 : 4][1].push(o); } return g.filter((x) => x[1].length); };
  let newCol = null, ask = null, filt = '';
  const noteOf = (k) => NOTES[k] || NOTES[k.replace(/_(left|right)$/, '')] || NOTES[k.replace(/_(left|right)(?=_)/, '')] || NOTES[k.split('_')[0]];
  function drawPanel() {
    const p = $('#panel'), t = p.scrollTop; if (!V) { p.innerHTML = '<button type="button" class="ib x" data-x aria-label="Close">✕</button><p>Structures appear here when a scan is open.</p>'; return; }
    newCol = newCol || COLS.find((c) => !list.some((x) => x.col === c)) || COLS[0]; const n = cur && cur.key && noteOf(cur.key);
    p.innerHTML = '<button type="button" class="ib x" data-x aria-label="Close">✕</button>' + (list.length ? '<h2>Your structures</h2>' + list.map((s) => '<div class="row" aria-current="' + (s === cur) + '"><button type="button" class="nm" data-go="' + s.id + '"><i style="background:' + s.col + '"></i><span>' + esc(s.name) + '<small>' + (s.sl.size ? slices(s.sl.size) : 'not started') + (s.key ? '' : ' · your own') + '</small></span></button><button type="button" data-eye="' + s.id + '" aria-pressed="' + !s.hide + '" aria-label="' + (s.hide ? 'Show ' : 'Hide ') + esc(s.name) + '">' + (s.hide ? 'Show' : 'Hide') + '</button><button type="button" data-ren="' + s.id + '" aria-label="Rename ' + esc(s.name) + '" title="Rename">✎</button><button type="button" data-del="' + s.id + '" aria-label="Delete ' + esc(s.name) + '" title="Delete">' + (ask === s.id ? 'Sure?' : '🗑') + '</button></div>').join('') : '') +
      (n && (n.identify || n.confuse) ? '<details' + (wide.matches ? ' open' : '') + '><summary><b>How to find it: ' + esc(cur.name) + '</b></summary><p>' + esc(n.identify || '') + '</p>' + (n.confuse ? '<p><b>Watch out for:</b> ' + esc(n.confuse) + '</p>' : '') + '</details>' : '') +
      '<h2>Practise a structure</h2><p>Draw it, then tap Compare to see how close you are to this site\'s teaching outline.</p><input type="search" id="find" placeholder="Find a structure" aria-label="Find a structure" value="' + esc(filt) + '"><div id="pk"></div>' +
      '<h2>My own structure</h2><p>Draw anything you like. There is no answer to compare it with.</p><form id="own"><input type="text" id="ownN" maxlength="40" placeholder="Name, e.g. CTV" aria-label="Name of your structure" autocomplete="off"><div class="sw" role="group" aria-label="Colour">' + COLS.map((c, i) => '<button type="button" data-col="' + c + '" style="background:' + c + '" aria-label="Colour ' + (i + 1) + '" aria-pressed="' + (c === newCol) + '"></button>').join('') + '</div><button type="submit" class="big">Add it</button></form>';
    picks(); p.scrollTop = t;
  }
  function picks() { const w = filt.toLowerCase().split(/\s+/).filter(Boolean); $('#pk').innerHTML = groups().map(([t, a]) => [t, a.filter((o) => w.every((x) => o.name.toLowerCase().includes(x)))]).filter((g) => g[1].length).map(([t, a]) => '<h3>' + t + '</h3><div class="pick">' + a.map((o) => '<button type="button" data-key="' + esc(o.key) + '">' + esc(nameOf(o)) + '</button>').join('') + '</div>').join('') || '<p>Nothing found. Try a shorter word, or add your own structure below.</p>'; }
  $('#panel').addEventListener('input', (e) => { if (e.target.id === 'find') { filt = e.target.value; picks(); } });
  $('#panel').addEventListener('submit', (e) => { e.preventDefault(); if (!V) return; const n = $('#ownN').value.trim() || 'My structure'; const s = make(n, newCol, null); newCol = null; choose(s.id, false); say(HINT[tool]); });
  $('#panel').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset, s = list.find((x) => x.id === +(d.eye || d.ren || d.del)); if (!d.del) ask = null;
    if ('x' in d) closePanels(); else if (d.go) choose(+d.go, true); else if (d.key) { filt = ''; start(d.key); } else if (d.col) { newCol = d.col; document.querySelectorAll('[data-col]').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.col === newCol))); }
    else if (d.eye) { s.hide = !s.hide; saveList(); ui(); }
    else if (d.ren) { const r = b.closest('.row'); r.innerHTML = '<input type="text" maxlength="40" aria-label="New name"><button type="button">Save</button>'; const i = r.firstChild; i.value = s.name; i.focus(); i.select(); const ok = () => { s.name = i.value.trim() || s.name; saveList(); ui(); }; i.addEventListener('keydown', (k) => { if (k.key === 'Enter') ok(); if (k.key === 'Escape') ui(); }); r.lastChild.onclick = (k) => { k.stopPropagation(); ok(); }; }
    else if (d.del) { if (s.sl.size && ask !== s.id) { ask = s.id; drawPanel(); return; } ask = null; list = list.filter((x) => x !== s); store('rtc|' + C.id + '|' + s.id, null); past = past.filter((x) => x.id !== s.id); future = future.filter((x) => x.id !== s.id); if (cur === s) { cur = list[0] || null; setCompare(false); prepRef(); } saveList(); ui(); }
  });
  function drawMore() {
    $('#more').innerHTML = '<button type="button" class="ib x" data-x aria-label="Close">✕</button><h2>Whole structure</h2><p>These change every slice you have contoured. One Undo takes it back.</p><div class="line"><button type="button" id="growB">Add a margin</button><input type="number" id="growN" min="1" max="30" step="1" value="7" aria-label="Margin in millimetres"> mm in the slice</div>' +
      (V && solid() ? '<p style="margin-top:10px"><button type="button" id="trimB" style="min-height:44px;padding:0 14px">Trim off bone and muscle</button></p><p>For nodal regions: draw round the vessels, add 7 mm (Taylor 2005; RTOG atlas, Small 2008), trim, then rub out any bowel.</p>' : '') + '<p><button type="button" id="wipe" style="min-height:44px;padding:0 14px">Clear every slice</button></p>' +
      '<h2>How it works</h2><p><b>Draw</b> round the structure in one stroke: it joins up and smooths itself. Draw across the edge and back to replace that part. A separate loop adds a second island.</p><p><b>Points</b>: tap round the edge; drag a point to adjust it. <b>Nudge</b>: push the edge with the circle. <b>Cut</b>: loop round a part to remove it (inside the contour it makes a hole), or draw a line across. <b>Erase</b>: rub out.</p><p><b>Slices</b>: drag the slice bar, scroll, or use ‹ ›. Contour a few slices, then <b>Interpolate</b> fills the gaps (dashed).</p><p><b>Zoom</b>: pinch with two fingers, or Ctrl and scroll. With a pen, one finger moves the picture. Right-drag moves it with a mouse.</p>' +
      '<p>Keys: <kbd>↑</kbd> <kbd>↓</kbd> slices · <kbd>1</kbd> to <kbd>6</kbd> tools · <kbd>[</kbd> <kbd>]</kbd> circle size · <kbd>I</kbd> interpolate · <kbd>C</kbd> compare · <kbd>Ctrl</kbd>+<kbd>Z</kbd> undo</p><p>Your contours are saved on this device only.</p><h2>About this scan</h2><p>' + esc(C ? C.credit : '') + '</p><p>' + esc(C && C.outlines || 'Outlines were made automatically and have not been checked by a consultant.') + '</p><p>For teaching only, not for clinical use. <a href="about.html">About and credits</a></p>';
  }
  $('#more').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; if ('x' in b.dataset) closePanels();
    if (b.id === 'growB') { const n = Math.max(1, Math.min(30, +$('#growN').value || 7)); everySlice((r) => G.grow(r, n), (k) => 'Added ' + n + ' mm on ' + slices(k) + '.'); }
    if (b.id === 'trimB') { const t = solid(); everySlice((r, k) => { const m = G.fromMask(maskAt(k, t), V.nx, V.ny, V.sx, V.sy), q = G.bool(r, m, 'cut'); return Math.abs(G.totalArea(q) - G.totalArea(r)) < 0.3 ? r : q; }, (k) => k ? 'Trimmed ' + slices(k) + ' off the outlined bones and muscles.' : 'Your contour does not touch any outlined bone or muscle.'); }
    if (b.id === 'wipe') { if (!cur || !cur.sl.size) return; if (b.textContent !== 'Tap again to clear') { b.textContent = 'Tap again to clear'; return; } closePanels(); commit([...cur.sl.keys()].map((k) => [k, null])); say('Cleared. Undo brings it back.'); }
  });

  // ---------- page ----------
  let hintT = null; function say(t, ms) { const h = $('#hint'); h.textContent = t; h.hidden = false; clearTimeout(hintT); hintT = setTimeout(hush, ms || 3800); } function hush() { clearTimeout(hintT); $('#hint').hidden = true; }
  function setDia(d) { dia = Math.max(2, Math.min(60, d)); $('#size').value = dia; $('#sizeV').textContent = dia + ' mm'; redraw(); }
  function setTool(t) { if (act) cancelAct(); if (t !== 'points') poly = null; tool = t; if (V && cur) say(HINT[t]); ui(); }
  function ui() {
    $('#curName').textContent = cur ? cur.name : 'Choose a structure'; $('#curDot').style.background = cur ? cur.col : ''; document.querySelectorAll('[data-t]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.t === tool)));
    $('#sizeBox').hidden = !(tool === 'nudge' || tool === 'erase'); $('#ptBox').hidden = !poly; $('#ptDone').disabled = !poly || poly.length < 3; $('#zv').textContent = V ? (z + 1) + ' / ' + V.nz : ''; const has = !!(cur && cur.sl.has(z));
    $('#undo').disabled = !past.length && !poly; $('#redo').disabled = !future.length; $('#cpDn').disabled = $('#cpUp').disabled = $('#clear').disabled = !has; $('#interp').disabled = $('#cmp').disabled = !cur;
    if (wide.matches || !$('#panel').hidden) { if (!$('#panel').contains(document.activeElement) || !/^(find|ownN)$/.test(document.activeElement.id)) drawPanel(); } score(); redraw();
  }
  $('#tools').addEventListener('click', (e) => { const b = e.target.closest('[data-t]'); if (b) setTool(b.dataset.t); });
  $('#undo').onclick = () => step(past, future, 'a'); $('#redo').onclick = () => step(future, past, 'b');
  $('#dn').onclick = () => setSlice(z - 1); $('#up').onclick = () => setSlice(z + 1); $('#cpDn').onclick = () => copyTo(-1); $('#cpUp').onclick = () => copyTo(1); $('#interp').onclick = interpolate; $('#clear').onclick = () => { if (cur && cur.sl.has(z)) commit([[z, null]]); };
  $('#cmp').onclick = () => { if (!cur) return; setCompare(!cmp); score(); redraw(); };
  $('#zi').onclick = () => { const [w, h] = size(); if (V) zoomAt(1.5, w / 2, h / 2); }; $('#zo').onclick = () => { const [w, h] = size(); if (V) zoomAt(1 / 1.5, w / 2, h / 2); }; $('#zf').onclick = () => V && fit();
  $('#size').oninput = (e) => setDia(+e.target.value); $('#ptDone').onclick = finishPoints; $('#ptX').onclick = () => { poly = null; ui(); };
  $('#win').onchange = (e) => { win = +e.target.value; redraw(); }; $('#phase').onchange = (e) => setPhase(+e.target.value); $('#scan').onchange = (e) => openScan(e.target.value);
  $('#curBtn').onclick = () => { if (wide.matches) { $('#more').hidden = true; $('#find') && $('#find').focus(); } else if ($('#panel').hidden) openPanel('panel'); else closePanels(); }; $('#moreBtn').onclick = () => ($('#more').hidden ? openPanel('more') : closePanels());
  window.addEventListener('keydown', (e) => {
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) && e.target.type !== 'range') return; if (e.key === 'Escape') { poly = null; closePanels(); ui(); return; } if (!V) return; const k = e.key.toLowerCase(), t = '123456'.indexOf(k);
    if ((e.ctrlKey || e.metaKey) && (k === 'z' || k === 'y')) { e.preventDefault(); if (k === 'y' || e.shiftKey) step(future, past, 'b'); else step(past, future, 'a'); return; } if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (k === ' ' && e.target.tagName !== 'BUTTON') { space = true; e.preventDefault(); } else if (k === 'arrowup' || k === 'pageup') { e.preventDefault(); setSlice(z + 1); } else if (k === 'arrowdown' || k === 'pagedown') { e.preventDefault(); setSlice(z - 1); } else if (e.target.id === 'strip' && k === 'arrowright') setSlice(z + 1); else if (e.target.id === 'strip' && k === 'arrowleft') setSlice(z - 1);
    else if (t >= 0 && k) setTool(['draw', 'points', 'nudge', 'cut', 'erase', 'move'][t]); else if (k === '[') setDia(dia - 1); else if (k === ']') setDia(dia + 1); else if (k === 'i') interpolate(); else if (k === 'c') $('#cmp').click(); else if (k === 'enter' && poly) finishPoints();
  });
  window.addEventListener('keyup', (e) => { if (e.key === ' ') space = false; }); window.addEventListener('pagehide', flush); document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
  new ResizeObserver(() => redraw()).observe($('#stage')); wide.addEventListener('change', () => { $('#panel').hidden = true; ui(); });
  (async () => {
    try { CASES = await fetch('cases.json').then((r) => r.json()); } catch (e) { $('#load').textContent = 'The scan list did not load. Check your connection and reload the page.'; return; }
    $('#scan').innerHTML = CASES.map((c) => '<option value="' + esc(c.id) + '">' + esc(c.title) + '</option>').join(''); fetch('notes.json').then((r) => r.json()).then((j) => { NOTES = j; if (V) ui(); }).catch(() => {});
    let id = QP.get('case'); if (!id) try { id = localStorage.getItem('rtv-case'); } catch (e) {} if (!CASES.some((c) => c.id === id)) id = CASES[0].id; openScan(id, QP.get('find'));
  })();
}
