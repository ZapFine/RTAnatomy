"""Shared by the test builders: where to put the arrow, and which part of the picture to show."""
import numpy as np
from scipy import ndimage as ndi
import vol
def point(C, q):
    """arrow tip: the deepest point of the structure's outline on the slice (or inside `rows`/`cols`, fractions of the picture)"""
    lab = vol.cut(C['sg'], q['view'], q['s']); m = np.isin(lab, [C['byKey'][k]['id'] for k in [q['key']] + q.get('also', [])])
    if not m.any(): raise SystemExit(f"{q['case']} {q['key']}: not on {q['view']} slice {q['s']}")
    H, W = m.shape; mm = m.copy()
    if q.get('rows'): mm[:int(q['rows'][0] * H)] = False; mm[int(q['rows'][1] * H):] = False
    if q.get('cols'): mm[:, :int(q['cols'][0] * W)] = False; mm[:, int(q['cols'][1] * W):] = False
    dt = ndi.distance_transform_edt(m) * mm; r, c = np.unravel_index(dt.argmax(), dt.shape)
    if not mm[r, c]: raise SystemExit(f"{q['case']} {q['key']}: nothing inside rows/cols")
    return [round((c + 0.5) / W, 4), round((r + 0.5) / H, 4)]
def box(C, q, p):
    """the part of the picture to show: the body without the air round it, or (zoom) a smaller window round the arrow or round `zkey`"""
    g = vol.grey(C, q['view'], q['s'], 'soft'); H, W = g.shape; sx, sy = vol.aspect(C['pix'], q['view'])
    lb, n = ndi.label(ndi.binary_opening(g > (40 if C['info'].get('mr') else 60), iterations=2))
    if not n: return None
    big = lb == (np.bincount(lb.ravel())[1:].argmax() + 1); rr, cc = np.nonzero(big); pad = 0.03
    x0, x1, y0, y1 = cc.min() / W - pad, (cc.max() + 1) / W + pad, rr.min() / H - pad, (rr.max() + 1) / H + pad
    if q.get('zoom'):
        cx, cy = p
        if q.get('zkey'):
            r2, c2 = np.nonzero(vol.cut(C['sg'], q['view'], q['s']) == C['byKey'][q['zkey']]['id']); cx, cy = (c2.mean() + .5) / W, (r2.mean() + .5) / H
        w = (x1 - x0) * q['zoom']; h = min(y1 - y0, max((y1 - y0) * q['zoom'], w * W * sx / (H * sy) * 0.8))
        x0n = min(max(cx - w / 2, x0), x1 - w); y0n = min(max(cy - h / 2, y0), y1 - h); x0, x1, y0, y1 = x0n, x0n + w, y0n, y0n + h
    return [round(max(0, x0), 4), round(max(0, y0), 4), round(min(1, x1), 4), round(min(1, y1), 4)]
def build(Q, prefix):
    out = []
    for i, q in enumerate(Q):
        C = vol.case(q['case'], q.get('phase', 0)); at = {'s': q['s']}
        mark = q.get('mark') or ('none' if q['type'] == 'tap' else 'arrow')
        p = point(C, q)
        if mark == 'arrow': at['p'] = p
        bx = box(C, q, p)
        if bx: at['box'] = bx
        if 'span' in q: at['span'] = q['span']
        if 'ang' in q: at['ang'] = q['ang']
        o = {'id': '%s%02d' % (prefix, i + 1), 'case': q['case'], 'view': q['view'], 'at': at, 'type': q['type'], 'key': q['key'], 'label': q['label'], 'ask': q['ask'], 'region': q['region'], 'mark': mark}
        for k in ('also', 'win', 'pet', 'phase'):
            if k in q: o[k] = q[k]
        if 'opts' in q: o['opts'] = q['opts']; o['a'] = q.get('a', 0)
        out.append(o)
    return out
