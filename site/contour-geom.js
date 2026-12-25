/* Contour geometry: smooth closed curves in millimetres. No page code here, so tools/test_contour_geom.js can run it in Node.
   A slice is a list of rings; a ring is a list of [x, y] points, closed, not self-crossing. Fill is even-odd: a ring inside a ring is a hole. */
(function (root) {
  const hyp = Math.hypot;
  const area = (R) => { let a = 0; for (let i = 0, n = R.length, j = n - 1; i < n; j = i++) a += R[j][0] * R[i][1] - R[i][0] * R[j][1]; return a / 2; };
  const totalArea = (S) => { let t = 0; orient(S).forEach((R) => (t += area(R))); return t; };
  const lengthOf = (P, closed) => { let L = 0; for (let i = 1; i < P.length; i++) L += hyp(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (closed && P.length > 1) L += hyp(P[0][0] - P[P.length - 1][0], P[0][1] - P[P.length - 1][1]); return L; };
  const inRing = (R, x, y) => { let c = false; for (let i = 0, n = R.length, j = n - 1; i < n; j = i++) { const a = R[i], b = R[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const inside = (S, x, y) => { let c = false; for (const R of S) if (inRing(R, x, y)) c = !c; return c; };
  const bbox = (S) => { const b = [1e9, 1e9, -1e9, -1e9]; for (const R of S) for (const p of R) { if (p[0] < b[0]) b[0] = p[0]; if (p[1] < b[1]) b[1] = p[1]; if (p[0] > b[2]) b[2] = p[0]; if (p[1] > b[3]) b[3] = p[1]; } return b; };
  const centroid = (R) => { let a = 0, x = 0, y = 0; for (let i = 0, n = R.length, j = n - 1; i < n; j = i++) { const k = R[j][0] * R[i][1] - R[i][0] * R[j][1]; a += k; x += (R[j][0] + R[i][0]) * k; y += (R[j][1] + R[i][1]) * k; } return Math.abs(a) < 1e-9 ? R[0].slice() : [x / (3 * a), y / (3 * a)]; };
  const rev = (R) => R.slice().reverse();
  // outer rings one way round, holes the other
  function orient(S) { return S.map((R, i) => { let d = 0; for (let j = 0; j < S.length; j++) { if (j === i) continue; let k = 0; for (const u of [0, 0.31, 0.67]) { const p = R[Math.floor(R.length * u)]; if (inRing(S[j], p[0], p[1])) k++; } if (k > 1) d++; } return (area(R) > 0) === (d % 2 === 0) ? R : rev(R); }); }
  // nearest point on a ring: {d, i (segment start), t, p}
  function nearest(R, x, y, open) {
    let best = { d: 1e18 }; const n = R.length;
    for (let i = 0; i < (open ? n - 1 : n); i++) { const a = R[i], b = R[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], q = dx * dx + dy * dy, t = q ? Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / q)) : 0, px = a[0] + dx * t, py = a[1] + dy * t, d = (x - px) * (x - px) + (y - py) * (y - py); if (d < best.d) best = { d, i, t, p: [px, py] }; }
    best.d = Math.sqrt(best.d); return best;
  }
  const distTo = (S, x, y) => { let d = 1e18; for (const R of S) { const k = nearest(R, x, y).d; if (k < d) d = k; } return d; };

  // ---------- smoothing ----------
  function resample(P, step, closed) {
    const Q = closed ? P.concat([P[0]]) : P, L = lengthOf(Q), n = Math.max(closed ? 8 : 1, Math.round(L / step)), out = [Q[0].slice()], ds = L / n; let acc = 0, want = ds;
    for (let i = 1; i < Q.length; i++) { const a = Q[i - 1], b = Q[i], d = hyp(b[0] - a[0], b[1] - a[1]); if (!d) continue; while (acc + d >= want - 1e-9 && out.length < n) { const t = (want - acc) / d; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); want += ds; } acc += d; }
    if (!closed) out.push(Q[Q.length - 1].slice());
    return out;
  }
  // Taubin smoothing: a shrinking pass then a slightly larger growing pass, so the curve gets smooth without getting smaller. mask (optional): how much each point may move, 0 to 1
  function taubin(P, times, closed, mask) {
    let A = P.map((p) => p.slice()); const n = A.length; if (n < 5) return A;
    for (let k = 0; k < times * 2; k++) { const f = k % 2 ? -0.53 : 0.5, B = new Array(n);
      for (let i = 0; i < n; i++) { const m = mask ? mask[i] : 1; if (!m || (!closed && (i === 0 || i === n - 1))) { B[i] = A[i]; continue; } const a = A[(i + n - 1) % n], b = A[(i + 1) % n], p = A[i]; B[i] = [p[0] + f * m * ((a[0] + b[0]) / 2 - p[0]), p[1] + f * m * ((a[1] + b[1]) / 2 - p[1])]; }
      A = B; }
    return A;
  }
  const stepFor = (len) => Math.max(0.2, Math.min(1, len / 140));
  // a hand-drawn stroke that goes round something: trim the overlap or bridge the gap where the ends meet, then smooth. px = millimetres per screen pixel
  function closeStroke(P, px) {
    const S = resample(P, 2 * px, false), n = S.length; if (n < 6) return null;
    const m = Math.floor(n * 0.25); let best = 1e18, bi = 0, bj = n - 1;
    for (let i = 0; i <= m; i++) for (let j = n - 1; j >= n - 1 - m; j--) { const c = hyp(S[i][0] - S[j][0], S[i][1] - S[j][1]) + 0.15 * 2 * px * (i + n - 1 - j); if (c < best) { best = c; bi = i; bj = j; } }
    return smoothRing(S.slice(bi, bj + 1), px);
  }
  function smoothRing(R, px) {
    const L = lengthOf(R, true), s = Math.min(Math.max(2, Math.min(3.2, L / px / 110)) * px, L / 24), T = taubin(resample(R, s, true), 14, true), out = resample(T, Math.max(s, stepFor(L)), true);
    return clean(out);
  }
  const smoothOpen = (P, px) => { const L = lengthOf(P), s = Math.min(Math.max(2, Math.min(3.2, L / px / 60)) * px, L / 8), T = taubin(resample(P, s, false), 14, false); return resample(T, Math.max(s, stepFor(L)), false); };
  // smooth closed curve through a few points (centripetal Catmull-Rom)
  function throughPoints(P, step) {
    const n = P.length, out = []; if (n < 3) return null;
    for (let i = 0; i < n; i++) {
      const p0 = P[(i + n - 1) % n], p1 = P[i], p2 = P[(i + 1) % n], p3 = P[(i + 2) % n], k = (a, b) => Math.max(1e-6, Math.sqrt(hyp(a[0] - b[0], a[1] - b[1])));
      const t1 = k(p0, p1), t2 = t1 + k(p1, p2), t3 = t2 + k(p2, p3), m = Math.max(2, Math.ceil(hyp(p1[0] - p2[0], p1[1] - p2[1]) / step));
      const L = (a, b, ta, tb, t) => [((tb - t) * a[0] + (t - ta) * b[0]) / (tb - ta), ((tb - t) * a[1] + (t - ta) * b[1]) / (tb - ta)];
      for (let j = 0; j < m; j++) { const t = t1 + (t2 - t1) * j / m, A1 = L(p0, p1, 0, t1, t), A2 = L(p1, p2, t1, t2, t), A3 = L(p2, p3, t2, t3, t), B1 = L(A1, A2, 0, t2, t), B2 = L(A2, A3, t1, t3, t); out.push(L(B1, B2, t1, t2, t)); }
    }
    return clean(out);
  }

  // ---------- crossings ----------
  const cross = (a, b, c, d) => { const rx = b[0] - a[0], ry = b[1] - a[1], sx = d[0] - c[0], sy = d[1] - c[1], q = rx * sy - ry * sx; if (Math.abs(q) < 1e-14) return null; const t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / q, u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / q; return t >= 0 && t < 1 && u >= 0 && u < 1 ? [t, u] : null; };
  const apart = (a, b, c, d) => (a[0] < c[0] && a[0] < d[0] && b[0] < c[0] && b[0] < d[0]) || (a[0] > c[0] && a[0] > d[0] && b[0] > c[0] && b[0] > d[0]) || (a[1] < c[1] && a[1] < d[1] && b[1] < c[1] && b[1] < d[1]) || (a[1] > c[1] && a[1] > d[1] && b[1] > c[1] && b[1] > d[1]);
  // turn a ring that crosses itself into simple rings: little loops are dropped, big ones kept and joined
  function clean(R) {
    const todo = [R], good = []; let guard = 0;
    while (todo.length && guard++ < 200) {
      const A = todo.pop(), n = A.length; if (n < 3) continue; let hit = null;
      for (let i = 0; i < n && !hit; i++) for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue; const a = A[i], b = A[i + 1], c = A[j], d = A[(j + 1) % n]; if (apart(a, b, c, d)) continue; const x = cross(a, b, c, d); if (x) { hit = [i, j, [a[0] + (b[0] - a[0]) * x[0], a[1] + (b[1] - a[1]) * x[0]]]; break; } }
      if (!hit) { good.push(A); continue; }
      const [i, j, X] = hit; todo.push([X].concat(A.slice(i + 1, j + 1)), [X].concat(A.slice(j + 1), A.slice(0, i + 1)));
    }
    if (!good.length) return [];
    const big = Math.max(...good.map((r) => Math.abs(area(r)))), keep = good.filter((r) => Math.abs(area(r)) > Math.max(0.05, big * 0.03)).sort((a, b) => Math.abs(area(b)) - Math.abs(area(a)));
    let S = keep.slice(0, 1); for (const r of keep.slice(1)) S = bool(S, [r], 'add'); return S;
  }

  // ---------- add, cut and overlap of two sets of rings. Untouched parts keep their exact points ----------
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5;
  function bool(A, B, op) {   // op: add, cut, both
    if (!A.length) return op === 'add' ? B : []; if (!B.length) return op === 'both' ? [] : A;
    for (let k = 0; k < 6; k++) { const e = 2e-6 * Math.pow(5, k), J = B.map((R) => { const dx = rnd() * e, dy = rnd() * e; return R.map((p) => [p[0] + dx + rnd() * e, p[1] + dy + rnd() * e]); }), r = bool1(orient(A), orient(J), op); if (r) return r; }
    return A;
  }
  function bool1(A, B, op) {
    const cuts = (S) => S.map((R) => R.map(() => null)), ca = cuts(A), cb = cuts(B), nodes = [], bb = B.map((R) => bbox([R]));
    A.forEach((R, ra) => { const n = R.length, ab = bbox([R]); B.forEach((Q, rb) => { const q = bb[rb], m = Q.length; if (ab[0] > q[2] || ab[2] < q[0] || ab[1] > q[3] || ab[3] < q[1]) return;
      for (let i = 0; i < n; i++) { const a = R[i], b = R[(i + 1) % n]; if ((a[0] < q[0] && b[0] < q[0]) || (a[0] > q[2] && b[0] > q[2]) || (a[1] < q[1] && b[1] < q[1]) || (a[1] > q[3] && b[1] > q[3])) continue;
        for (let j = 0; j < m; j++) { const c = Q[j], d = Q[(j + 1) % m]; if (apart(a, b, c, d)) continue; const x = cross(a, b, c, d); if (!x) continue; const id = nodes.length; nodes.push([a[0] + (b[0] - a[0]) * x[0], a[1] + (b[1] - a[1]) * x[0]]); (ca[ra][i] || (ca[ra][i] = [])).push([x[0], id]); (cb[rb][j] || (cb[rb][j] = [])).push([x[1], id]); } } }); });
    const chains = [], whole = [];
    const take = (S, cut, O, want, flip) => S.forEach((R, r) => {
      const seq = []; R.forEach((p, i) => { seq.push({ p }); if (cut[r][i]) cut[r][i].sort((a, b) => a[0] - b[0]).forEach(([, id]) => seq.push({ p: nodes[id], id })); });
      const s = seq.findIndex((x) => x.id != null); if (s < 0) { if (inside(O, R[0][0], R[0][1]) === want) whole.push(flip ? rev(R) : R); return; }
      const T = seq.slice(s).concat(seq.slice(0, s + 1)); let cur = [T[0]];
      for (let i = 1; i < T.length; i++) { cur.push(T[i]); if (T[i].id == null) continue;
        let L = -1, mid = null; for (let k = 1; k < cur.length; k++) { const a = cur[k - 1].p, b = cur[k].p, d = hyp(a[0] - b[0], a[1] - b[1]); if (d > L) { L = d; mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; } }
        if (inside(O, mid[0], mid[1]) === want) chains.push(flip ? { from: cur[cur.length - 1].id, to: cur[0].id, pts: cur.map((x) => x.p).reverse() } : { from: cur[0].id, to: cur[cur.length - 1].id, pts: cur.map((x) => x.p) }); cur = [T[i]]; }
    });
    take(A, ca, B, op === 'both', false); take(B, cb, A, op !== 'add', op === 'cut');
    const from = new Map(); for (const c of chains) { if (from.has(c.from)) return null; from.set(c.from, c); }
    const out = whole.slice();
    while (from.size) { const c0 = from.values().next().value; let c = c0, P = [], J = []; for (;;) { from.delete(c.from); J.push(c.pts[0]); P = P.concat(c.pts.slice(0, -1)); if (c.to === c0.from) break; c = from.get(c.to); if (!c) return null; } out.push(soften(P, J)); }
    return out.filter((R) => R && R.length > 2 && Math.abs(area(R)) > 0.3);
  }
  // round off the corners left where two curves were joined (about 1.5 mm either side), and tidy the point spacing there
  function soften(P, J, r) {
    const L = lengthOf(P, true); r = Math.min(r || 1.5, L / 12); const near = (p) => { let d = 1e9; for (const j of J) { const k = hyp(p[0] - j[0], p[1] - j[1]); if (k < d) d = k; } return d; }, s = stepFor(L), s2 = Math.min(s, r / 3), Q = [];
    for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], last = Q[Q.length - 1]; if (!last || hyp(a[0] - last[0], a[1] - last[1]) > s2 * 0.3) Q.push(a); const d = hyp(a[0] - b[0], a[1] - b[1]); if (d > s2 * 1.6 && (near(a) < r || near(b) < r)) { const n = Math.ceil(d / s2); for (let k = 1; k < n; k++) Q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } }
    if (Q.length < 5) return P; const mask = Q.map((p) => { const d = near(p); return d < r ? 1 - d / r * 0.7 : 0; }); return taubin(Q, 6, true, mask);
  }

  // ---------- tools ----------
  // a loop: added to what is there; if it goes round nearly the same area as one island it replaces that outline
  function addLoop(S, loop) {
    let rest = S; for (const l of loop) { const la = Math.abs(area(l)), i = rest.findIndex((R) => { const a = Math.abs(area(R)), o = Math.abs(totalArea(bool([R], [l], 'both'))); return o / (a + la - o) > 0.7; }); if (i >= 0) rest = rest.filter((_, k) => k !== i); }
    const holes = rest.filter((R) => !S.length || rest.some((Q) => Q !== R && inRing(Q, R[0][0], R[0][1]))), base = rest === S ? S : rest;
    return bool(base, loop, 'add') || holes;
  }
  // an open stroke that crosses an outline twice (or starts or ends on it): the section between is replaced. Returns null if it does not apply
  function reshape(S, P, px, snap) {
    let pick = null;
    S.forEach((R, ri) => {
      const H = [], n = R.length; let s = 0;
      const e0 = nearest(R, P[0][0], P[0][1]), e1 = nearest(R, P[P.length - 1][0], P[P.length - 1][1]);
      for (let k = 0; k + 1 < P.length; k++) { const a = P[k], b = P[k + 1], d = hyp(a[0] - b[0], a[1] - b[1]); for (let i = 0; i < n; i++) { const c = R[i], e = R[(i + 1) % n]; if (apart(a, b, c, e)) continue; const x = cross(a, b, c, e); if (x) H.push({ s: s + d * x[0], k, i, t: x[1], p: [a[0] + (b[0] - a[0]) * x[0], a[1] + (b[1] - a[1]) * x[0]] }); } s += d; }
      H.sort((a, b) => a.s - b.s);
      // an end lying close to the outline counts as touching it
      if (e0.d < snap && (!H.length || H[0].s > snap)) H.unshift({ s: 0, k: -1, i: e0.i, t: e0.t, p: e0.p });
      if (e1.d < snap && (!H.length || H[H.length - 1].s < s - snap)) H.push({ s, k: P.length - 1, i: e1.i, t: e1.t, p: e1.p });
      if (H.length < 2) return; const a = H[0], b = H[H.length - 1], span = b.s - a.s; if (span < 3 * px || (pick && pick.span >= span)) return; pick = { ri, a, b, span };
    });
    if (!pick) return null;
    const { ri, a, b } = pick, R = S[ri], n = R.length, mid = smoothOpen([a.p].concat(P.slice(a.k + 1, b.k + 1), [b.p]), px);
    const arc = (u, v) => { const out = []; let i = u.i; if (u.i === v.i && v.t >= u.t) return out; do { i = (i + 1) % n; out.push(R[i]); } while (i !== v.i); return out; };   // outline points going forwards from u to v
    const fwd = arc(a, b), back = arc(b, a);   // two ways to close: keep `back` (replace fwd) or keep `fwd` (replace back)
    const d1 = Math.abs(area(mid.concat(rev(fwd)))), d2 = Math.abs(area(mid.concat(back))), ring = d1 <= d2 ? mid.concat(back) : mid.concat(rev(fwd));
    const made = clean(soften(ring, [a.p, b.p], 2)); if (!made.length) return null;
    return tidy(S.map((Q, i) => (i === ri ? made : [Q])).flat());
  }
  // after a push or a reshape: no ring crosses itself or another ring
  function tidy(S) {
    const O = orient(S), sign = O.map((R) => area(R) > 0); let out = [];
    O.forEach((R, i) => { if (sign[i]) out = bool(out, clean(R), 'add'); }); O.forEach((R, i) => { if (!sign[i]) out = bool(out, clean(R), 'cut'); });
    return out.filter((R) => Math.abs(area(R)) > 0.3);
  }
  // the pusher: any edge the circle touches is moved to its rim
  function push(S, c, r) {
    let hit = false;
    const out = S.map((R) => {
      const b = bbox([R]); if (c[0] + r < b[0] || c[0] - r > b[2] || c[1] + r < b[1] || c[1] - r > b[3]) return R;
      const step = Math.min(stepFor(lengthOf(R, true)), r / 5), Q = [], n = R.length; let touched = false;
      for (let i = 0; i < n; i++) { const a = R[i], e = R[(i + 1) % n]; Q.push(a); const d = hyp(a[0] - e[0], a[1] - e[1]); if (d > step * 1.5 && nearest([a, e], c[0], c[1], true).d < r * 1.3) { const m = Math.ceil(d / step); for (let k = 1; k < m; k++) Q.push([a[0] + (e[0] - a[0]) * k / m, a[1] + (e[1] - a[1]) * k / m]); } }
      const M = Q.map((p) => { const dx = p[0] - c[0], dy = p[1] - c[1], d = hyp(dx, dy); if (d >= r) return p; touched = true; return d < 1e-9 ? [c[0] + r, c[1]] : [c[0] + dx / d * r, c[1] + dy / d * r]; });
      if (!touched) return R; hit = true;
      const K = M.filter((p, i) => { const q = M[(i + M.length - 1) % M.length]; return i % 2 || hyp(p[0] - q[0], p[1] - q[1]) > step * 0.45; });
      if (K.length < 5) return R;
      const mask = K.map((p) => { const d = hyp(p[0] - c[0], p[1] - c[1]); return d > r * 1.35 ? 0 : d > r * 1.001 ? 0.8 : 0.15; }); return taubin(K, 2, true, mask);
    });
    return hit ? out : S;
  }
  // at the end of a push or a rub: round off any corner sharper than about 15 degrees
  function settle(S, r) {
    return S.map((R) => { for (let k = 0; k < 4; k++) { const n = R.length, J = R.filter((p, i) => { const a = R[(i + n - 1) % n], b = R[(i + 1) % n], t = Math.atan2((p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0]), (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1])); return Math.abs(t) > 0.26; }); if (!J.length || J.length > n / 3) break; R = soften(R, J, r || 1.5); } return R; });
  }
  // rounded bar from a to b: the area swept by a circle
  function capsule(a, b, r) { const n = Math.max(20, Math.ceil(Math.PI * r / Math.min(0.6, r / 6))), t0 = Math.atan2(b[1] - a[1], b[0] - a[0]), out = []; for (let i = 0; i <= n; i++) { const t = t0 - Math.PI / 2 + Math.PI * i / n; out.push([b[0] + r * Math.cos(t), b[1] + r * Math.sin(t)]); } for (let i = 0; i <= n; i++) { const t = t0 + Math.PI / 2 + Math.PI * i / n; out.push([a[0] + r * Math.cos(t), a[1] + r * Math.sin(t)]); } return out.filter((p, i) => { const q = out[(i + out.length - 1) % out.length]; return hyp(p[0] - q[0], p[1] - q[1]) > 1e-6; }); }

  // ---------- fields: signed distance on a grid (negative inside), and curves back out of a grid ----------
  function field(S, box, h) {
    const W = Math.ceil((box[2] - box[0]) / h) + 1, H = Math.ceil((box[3] - box[1]) / h) + 1, f = new Float32Array(W * H), sg = []; for (const R of S) for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length], dx = b[0] - a[0], dy = b[1] - a[1]; sg.push(a[0], a[1], dx, dy, 1 / (dx * dx + dy * dy || 1)); }
    for (let r = 0; r < H; r++) { const y = box[1] + r * h; for (let c = 0; c < W; c++) { const x = box[0] + c * h; let m = 1e18, on = false; for (let k = 0; k < sg.length; k += 5) { const px = x - sg[k], py = y - sg[k + 1], dx = sg[k + 2], dy = sg[k + 3]; let t = (px * dx + py * dy) * sg[k + 4]; t = t < 0 ? 0 : t > 1 ? 1 : t; const ex = px - dx * t, ey = py - dy * t, d = ex * ex + ey * ey; if (d < m) m = d; if ((py < 0) !== (py - dy < 0) && px < dx * py / dy) on = !on; } f[c + r * W] = on ? -Math.sqrt(m) : Math.sqrt(m); } }
    return { f, W, H, x0: box[0], y0: box[1], h, hy: h };
  }
  // closed curves where the grid crosses `level` (inside is below it)
  function march(G, level) {
    const { f, W, H } = G, next = new Map(), pt = new Map(), V = (c, r) => (c < 0 || r < 0 || c >= W || r >= H ? 1e3 : f[c + r * W] - level);
    const lerp = (a, b) => (Math.abs(b) >= 1e3 || Math.abs(a) >= 1e3 ? 0.5 : a / (a - b)), kh = (c, r) => (r + 1) * (W + 2) * 2 + (c + 1) * 2, kv = (c, r) => kh(c, r) + 1;
    const X = (c) => G.x0 + c * G.h, Y = (r) => G.y0 + r * G.hy;
    for (let r = -1; r < H; r++) for (let c = -1; c < W; c++) {
      const a = V(c, r), b = V(c + 1, r), d = V(c + 1, r + 1), e = V(c, r + 1), code = (a < 0 ? 8 : 0) | (b < 0 ? 4 : 0) | (d < 0 ? 2 : 0) | (e < 0 ? 1 : 0); if (!code || code === 15) continue;
      const T = kh(c, r), B = kh(c, r + 1), L = kv(c, r), Rr = kv(c + 1, r);
      if ((a < 0) !== (b < 0)) pt.set(T, [X(c + lerp(a, b)), Y(r)]); if ((e < 0) !== (d < 0)) pt.set(B, [X(c + lerp(e, d)), Y(r + 1)]); if ((a < 0) !== (e < 0)) pt.set(L, [X(c), Y(r + lerp(a, e))]); if ((b < 0) !== (d < 0)) pt.set(Rr, [X(c + 1), Y(r + lerp(b, d))]);
      const g = (p, q) => next.set(p, q), mid = (a + b + d + e) / 4 < 0;   // walk with the inside on one constant side
      switch (code) { case 8: g(T, L); break; case 7: g(L, T); break; case 4: g(Rr, T); break; case 11: g(T, Rr); break; case 2: g(B, Rr); break; case 13: g(Rr, B); break; case 1: g(L, B); break; case 14: g(B, L); break;
        case 12: g(Rr, L); break; case 3: g(L, Rr); break; case 6: g(B, T); break; case 9: g(T, B); break;
        case 10: if (mid) { g(T, Rr); g(B, L); } else { g(T, L); g(B, Rr); } break; case 5: if (mid) { g(L, T); g(Rr, B); } else { g(Rr, T); g(L, B); } break; }
    }
    const out = []; while (next.size) { const s = next.keys().next().value, R = []; let k = s; while (next.has(k)) { R.push(pt.get(k)); const n = next.get(k); next.delete(k); k = n; } if (R.length > 2) out.push(R.filter((p, i) => { const q = R[(i + 1) % R.length]; return hyp(p[0] - q[0], p[1] - q[1]) > 1e-6; })); }
    return out;
  }
  const refine = (R, h, times) => { const L = lengthOf(R, true), s = Math.min(h, L / 16); return resample(taubin(resample(R, s, true), times, true), Math.max(stepFor(L), Math.min(s, 0.6)), true); };
  const grid = (b, pad, n) => { const w = Math.max(b[2] - b[0], b[3] - b[1]) + 2 * pad, h = Math.max(0.25, Math.min(1.5, w / (n || 110))); return [[b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad], h]; };
  // a margin all round, in the slice plane
  function grow(S, mm) { if (!S.length) return S; const [box, h] = grid(bbox(S), Math.max(0, mm) + 2); return march(field(S, box, h), mm).filter((R) => R.length > 4 && Math.abs(area(R)) > 0.5).map((R) => refine(R, h, 3)); }
  // islands: each outer ring with its holes
  function islands(S) { const O = orient(S), out = O.filter((R) => area(R) > 0).map((R) => [R]); O.filter((R) => area(R) <= 0).forEach((h) => { let b = null; for (const g of out) if (inRing(g[0], h[0][0], h[0][1]) && (!b || area(g[0]) < area(b[0]))) b = g; if (b) b.push(h); }); return out; }
  // shapes in between slice A and slice B, at fractions ts. Islands are paired and slid along with their centres, so a structure that moves sideways does not thin out
  function between(A, B, ts) {
    const ia = islands(A), ib = islands(B), out = ts.map(() => []); let pairs = [];
    if (ia.length === ib.length && ia.length) { const left = ib.map((g) => [g, centroid(g[0])]); for (const g of ia) { const c = centroid(g[0]); left.sort((p, q) => hyp(p[1][0] - c[0], p[1][1] - c[1]) - hyp(q[1][0] - c[0], q[1][1] - c[1])); const m = left.shift(); pairs.push([g, m[0], c, m[1]]); } }
    else pairs = [[A, B, [0, 0], [0, 0]]];
    for (const [a, b, ca, cb] of pairs) {
      const at = (S, c) => S.map((R) => R.map((p) => [p[0] - c[0], p[1] - c[1]])), a0 = at(a, ca), b0 = at(b, cb), [box, h] = grid(bbox(a0.concat(b0)), 3), fa = field(a0, box, h), fb = field(b0, box, h);
      ts.forEach((t, k) => { const f = new Float32Array(fa.f.length); for (let i = 0; i < f.length; i++) f[i] = fa.f[i] * (1 - t) + fb.f[i] * t; const dx = ca[0] * (1 - t) + cb[0] * t, dy = ca[1] * (1 - t) + cb[1] * t; const R = march(Object.assign({}, fa, { f }), 0).filter((r) => r.length > 4 && Math.abs(area(r)) > 0.5).map((r) => refine(r, h, 3).map((p) => [p[0] + dx, p[1] + dy])); out[k] = pairs.length > 1 ? bool(out[k], R, 'add') : R; });
    }
    return out;
  }
  // smooth outline of a 0/1 picture (W x H voxels of sx x sy mm)
  function fromMask(m, W, H, sx, sy) {
    let a = W, b = H, c = -1, d = -1; for (let r = 0; r < H; r++) for (let x = 0; x < W; x++) if (m[x + r * W]) { if (x < a) a = x; if (x > c) c = x; if (r < b) b = r; if (r > d) d = r; } if (c < 0) return [];
    a--; b--; const w = c - a + 2, h = d - b + 2, f = new Float32Array(w * h); for (let r = 0; r < h; r++) for (let x = 0; x < w; x++) { const X = x + a, Y = r + b; f[x + r * w] = X >= 0 && Y >= 0 && X < W && Y < H && m[X + Y * W] ? -1 : 1; }
    return march({ f, W: w, H: h, x0: (a + 0.5) * sx, y0: (b + 0.5) * sy, h: sx, hy: sy }, 0).map((R) => { const n = Math.abs(area(R)) / (sx * sy); return n < 12 ? R : refine(R, Math.min(sx, sy) * 0.8, n < 60 ? 6 : 16); });
  }

  // ---------- measuring ----------
  // how much of each voxel is covered (0 to 1)
  function cover(S, W, H, sx, sy) {
    const out = new Float32Array(W * H), N = 4; if (!S.length) return out; const b = bbox(S), r0 = Math.max(0, Math.floor(b[1] / sy)), r1 = Math.min(H - 1, Math.floor(b[3] / sy));
    for (let r = r0; r <= r1; r++) for (let k = 0; k < N; k++) { const y = (r + (k + 0.5) / N) * sy, xs = []; for (const R of S) for (let i = 0, n = R.length, j = n - 1; i < n; j = i++) { const p = R[i], q = R[j]; if ((p[1] > y) !== (q[1] > y)) xs.push(((q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) + p[0]) / sx); } xs.sort((p, q) => p - q);
      for (let i = 0; i + 1 < xs.length; i += 2) { const a = Math.max(0, xs[i]), z = Math.min(W, xs[i + 1]); for (let c = Math.floor(a); c < z; c++) out[c + r * W] += (Math.min(z, c + 1) - Math.max(a, c)) / N; } }
    return out;
  }
  // yours (rings) against the outline (mask and its rings): overlap parts, and distances between the two edges
  function compare(S, mask, ref, W, H, sx, sy) {
    const u = cover(S, W, H, sx, sy); let A = 0, B = 0, I = 0; for (let i = 0; i < u.length; i++) { A += u[i]; B += mask[i]; I += Math.min(u[i], mask[i]); }
    let sum = 0, n = 0; const side = [[0, 0], [0, 0], [0, 0], [0, 0]];   // front, back, screen left, screen right: how far yours lies outside (+) or inside (-)
    if (S.length && ref.length) { const b = bbox(ref), cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, ex = Math.max(1, b[2] - b[0]), ey = Math.max(1, b[3] - b[1]);
      for (const R of S) for (const p of resample(R, 0.7, true)) { const d = distTo(ref, p[0], p[1]); sum += d; n++; const s = inside(ref, p[0], p[1]) ? -d : d, dx = (p[0] - cx) / ex, dy = (p[1] - cy) / ey, k = Math.abs(dy) > Math.abs(dx) ? (dy < 0 ? 0 : 1) : dx < 0 ? 2 : 3; side[k][0] += s; side[k][1]++; }
      for (const R of ref) for (const p of resample(R, 0.7, true)) { sum += distTo(S, p[0], p[1]); n++; } }
    return { A, B, I, dice: A + B ? 2 * I / (A + B) : 1, sum, n, msd: n ? sum / n : null, side: side.map(([s, k]) => [k ? s / k : 0, k]) };
  }

  // ---------- saving: points to the nearest 0.02 mm, as differences, in text (about 4 characters a point) ----------
  const A64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', Q = 50;
  function pack(S) { return S.map((R) => { let x = 0, y = 0, s = ''; const put = (v) => { v = v < 0 ? -v * 2 + 1 : v * 2; do { let d = v & 31; v >>>= 5; if (v) d |= 32; s += A64[d]; } while (v); }; for (const p of R) { const a = Math.round(p[0] * Q), b = Math.round(p[1] * Q); put(a - x); put(b - y); x = a; y = b; } return s; }).join('.'); }
  function unpack(t) { if (!t) return []; return t.split('.').map((s) => { const n = []; let v = 0, k = 0; for (const ch of s) { const d = A64.indexOf(ch); v |= (d & 31) << k; if (d & 32) k += 5; else { n.push(v & 1 ? -(v >>> 1) : v >>> 1); v = k = 0; } } const R = []; let x = 0, y = 0; for (let i = 0; i + 1 < n.length; i += 2) { x += n[i]; y += n[i + 1]; R.push([x / Q, y / Q]); } return R; }).filter((R) => R.length > 2); }

  const api = { area, totalArea, lengthOf, inRing, inside, bbox, centroid, orient, nearest, distTo, resample, taubin, closeStroke, smoothRing, throughPoints, clean, bool, addLoop, reshape, tidy, push, settle, capsule, field, march, grow, islands, between, fromMask, cover, compare, pack, unpack };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.CG = api;
})(typeof window !== 'undefined' ? window : globalThis);
