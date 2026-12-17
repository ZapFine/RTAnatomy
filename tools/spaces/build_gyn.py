#!/usr/bin/env python3
"""Spaces and nodal regions for the female pelvis scan (`gyn`), drawn by geometry from the existing outlines.
Teaching approximations, NOT contours. Run from the repo root:  python3 tools/spaces/build_gyn.py [--write]
Without --write it only saves the new label map to /tmp for checking (see render.py).
Axes of the arrays: [z, y, x]; z up, y to the front, x to the patient's right (x high = right)."""
import sys, os, json, gzip, base64, struct
import numpy as np
from scipy import ndimage as ni
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'test_builder'))
import vol
SITE = vol.SITE
C = vol.case('gyn'); SG0 = C['sg']; HU = C['lut'][C['ct']].astype(np.int16); K = {k: o['id'] for k, o in C['byKey'].items()}
nz, ny, nx = SG0.shape
sg = SG0.copy()
Z, Y, X = np.mgrid[0:nz, 0:ny, 0:nx]
def ball(r):
    g = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]; return (g ** 2).sum(0) <= r * r
def disc(r):                                         # in-plane only
    g = np.mgrid[-r:r + 1, -r:r + 1]; return ((g ** 2).sum(0) <= r * r)[None]
XM = 195 + (np.arange(nz) - 35) * (5 / 105.0)        # midline x on each slice (pubic symphysis 195, sacrum 200)
XMv = XM[:, None, None]
SIDE = {'right': X > XMv, 'left': X < XMv}
fat = (HU > -200) & (HU < -25)
body = ni.binary_fill_holes(ni.binary_opening(HU > -400, disc(3)))
deep = ni.binary_erosion(body, disc(6))              # at least 6 mm under the skin
BONE = np.isin(SG0, list(range(1, 37)) + [39, 40] + list(range(93, 105)))
MUSC = np.isin(SG0, [37, 38] + list(range(68, 78)))
def ids(*ks): return np.isin(SG0, [K[k] for k in ks])
def fatty(zone, r=3):
    """Fat inside the zone, closed so that small vessels and nodes in the fat are kept but organs and muscle are not."""
    f = fat & zone
    return ni.binary_closing(f, ball(r)) & zone | f
def clean(m, r=1, keep=1):
    m = ni.binary_opening(m, ball(r))
    lab, n = ni.label(m)
    if n == 0: return m
    sz = ni.sum(m, lab, range(1, n + 1)); order = np.argsort(sz)[::-1][:keep]
    return np.isin(lab, [o + 1 for o in order if sz[o] > 300])
new = {}                                             # key -> mask

# ---- 1. Obturator nodal regions: redrawn (the old strip sat too low, on obturator internus below the obturator canal) ----
sg[np.isin(sg, [K['nodes_obturator_right'], K['nodes_obturator_left']])] = 0
for s in ('right', 'left'):
    wall = (BONE | MUSC) & SIDE[s] & (np.abs(X - XMv) > 25)
    d = ni.distance_transform_edt(~wall)
    # medial to the side wall: no wall voxel further medial on the same row
    w = wall if s == 'right' else wall[:, :, ::-1]
    medial = (np.cumsum(w, axis=2) == 0)             # counting from x=0 for right side (x small = medial side)
    if s == 'left': medial = medial[:, :, ::-1]
    medial &= SIDE[s]
    ztop = np.where(ids('internal_iliac_artery_' + s).any((1, 2)))[0].max()
    zbot = np.where(ids('obturator_foramen_' + s).any((1, 2)))[0].max() + 8       # just above the obturator canal: top of the foramen
    yant = np.full(nz, 0.0); ypost = np.full(nz, 0.0)
    ev = ids('external_iliac_vein_' + s); ii = np.isin(SG0, [K['nodes_internal_iliac_' + s]])
    spine_y = np.where(ids('ischial_spine_' + s))[1].max()
    canal_y = np.where(ids('obturator_foramen_' + s))[1].max()
    last = None
    for z in range(zbot, ztop + 1):
        ys = np.where(ev[z])[0]; yant[z] = min(ys.mean() if len(ys) else canal_y, canal_y + (z - zbot) * 0.6 + 4)
        yi = np.where(ii[z])[0]
        ypost[z] = yi.mean() if len(yi) > 30 else spine_y - 12
        ypost[z] = min(ypost[z], yant[z] - 12)
    zone = (d <= 17) & medial & (Z >= zbot) & (Z <= ztop) & (Y <= yant[:, None, None]) & (Y >= ypost[:, None, None])
    m = fatty(zone) & (sg == 0)
    new['nodes_obturator_' + s] = clean(m, 1)

# ---- 2. Inguinal (femoral triangle) nodal regions ----
for s in ('right', 'left'):
    seed = ids('external_iliac_artery_' + s, 'external_iliac_vein_' + s)
    zs = np.where(seed.any((1, 2)))[0].min()
    cy, cx = [int(v.mean()) for v in np.where(seed[zs])]
    cand = (HU > 105) & (HU < 400) & (sg == 0) & deep & (Z <= zs + 1) & (np.abs(Y - cy) < 28) & (np.abs(X - cx) < 30)
    cand = ni.binary_opening(cand, disc(1))
    lab, n = ni.label(cand | (seed & (Z <= zs + 3)))
    hit = np.unique(lab[seed & (Z <= zs + 3)]); ves = np.isin(lab, hit[hit > 0]) & (sg == 0)
    ves |= seed
    ztop = 62                                        # about where the vessels cross the superior pubic ramus (inguinal ligament)
    zbot = int(np.where(ids('ischial_tuberosity_' + s).any((1, 2)))[0].min())
    ves &= (Z >= zbot) & (Z <= ztop)
    new['_fem_' + s] = ves & (sg == 0)
    # margin: 20 mm in front, 15 mm medial, 8 mm lateral, 4 mm behind (boundaries after the AGITG 2012 anal atlas)
    med = -1 if s == 'right' else 1
    k = np.zeros((1, 41, 33), bool)                  # [z, y, x] offsets, centre at (0, 20, 16)
    for dy in range(-4, 21):
        for dx in range(-16, 17):
            lat = dx * (-med)                        # >0 = lateral
            if -15 <= lat <= 8 and (dy / 20.0) ** 2 + (dx / 16.0) ** 2 <= 1.15: k[0, dy + 20, dx + 16] = True
    zone = ni.binary_dilation(ves, structure=k)
    zone &= (Z >= zbot) & (Z <= ztop) & deep
    m = (fatty(zone, 3) | (ves & zone)) & (sg == 0)
    new['nodes_inguinal_' + s] = clean(m, 1)

# ---- 3. Mesorectum ----
zr0, zr1 = 78, 116
rect = ids('rectum') & (np.abs(X - XMv) < 38) & (Y < 85) & (Z >= 56) & (Z <= zr1 + 4)
lab, n = ni.label(rect); 
if n > 1:
    sz = ni.sum(rect, lab, range(1, n + 1)); rect = lab == (np.argmax(sz) + 1)
d = ni.distance_transform_edt(~rect, sampling=(2.0, 1, 1))
ymaxr = np.array([np.where(rect[z])[0].max() if rect[z].any() else 0 for z in range(nz)])
zone = (d <= 16) & (Z >= zr0) & (Z <= zr1) & (Y <= ymaxr[:, None, None] + 5) & (np.abs(X - XMv) < 45)
new['_rect'] = rect
meso_zone = zone

# ---- 4. Ischioanal fossae ----
for s in ('right', 'left'):
    gm = ids('gluteus_maximus_' + s); oi = ids('obturator_internus_' + s); tub = ids('ischial_tuberosity_' + s, 'ischium_' + s)
    ztop = 72
    ypost = np.zeros(nz); xlat = np.zeros(nz)
    for z in range(0, ztop + 1):
        g = np.where(gm[z]); 
        if len(g[0]) == 0: ypost[z] = ypost[z - 1]; continue
        dx = np.abs(g[1] - XM[z]); medial = dx <= dx.min() + 12       # the medial 12 mm of gluteus maximus
        ypost[z] = g[0][medial].max()                                  # its front edge
    ypost = ni.uniform_filter1d(ypost, 5)
    wall = (oi | tub | gm | BONE) & SIDE[s]
    w = wall if s == 'right' else wall[:, :, ::-1]
    medial = (np.cumsum(w, axis=2) == 0)
    if s == 'left': medial = medial[:, :, ::-1]
    yant = np.where(ids('ischial_tuberosity_' + s))[1].max() + 3
    zone = medial & SIDE[s] & (Z <= ztop) & (Y >= ypost[:, None, None]) & (Y <= yant) & (np.abs(X - XMv) < 70) & deep & ~meso_zone
    f = fat & zone & (sg == 0)
    core = ni.binary_erosion(f, ball(2))
    lab, n = ni.label(core); sz = ni.sum(core, lab, range(1, n + 1)); core = lab == (np.argmax(sz) + 1)
    m = ni.binary_dilation(core, ball(3)) & f
    m = ni.binary_closing(m, ball(2)) & zone & (sg == 0) & (HU < 20)
    new['space_ischioanal_' + s] = clean(m, 1)

m = fatty(meso_zone, 3) & (sg == 0)
for k in list(new):
    if k.startswith('space_ischioanal'): m &= ~new[k]
new['space_mesorectum'] = clean(m, 1, keep=4)

# ---- 5. Parametria ----
ut = ids('uterus'); zp0, zp1 = 84, 104
for s in ('right', 'left'):
    zone = np.zeros_like(ut)
    for z in range(zp0, zp1 + 1):
        u = np.where(ut[z]); 
        if len(u[0]) == 0: continue
        y0, y1 = u[0].min(), u[0].max()
        ys = slice(y0 + 2, int(u[0].mean()) + 9)
        row = SIDE[s][z, ys] & ~ut[z, ys]
        # from the edge of the uterus outwards to the pelvic side wall
        zone[z, ys] = row
    dw = ni.distance_transform_edt(~((BONE | MUSC) & SIDE[s]))
    du = ni.distance_transform_edt(~ut)
    zone &= (du <= 30) & (dw > 12)
    taken = sg != 0
    for k in new:
        if not k.startswith('_'): taken |= new[k]
    m = zone & ~taken & (HU > -200)
    # must touch the uterus: keep what is connected to it
    lab, n = ni.label(m); hit = np.unique(lab[ni.binary_dilation(ut, ball(2)) & m]); m = np.isin(lab, hit[hit > 0])
    new['space_parametrium_' + s] = clean(m, 2)

NEW = [  # id, key, name, cat, tier
    (85, 'nodes_obturator_right', None, None, None), (86, 'nodes_obturator_left', None, None, None),
    (105, 'nodes_inguinal_right', 'Right inguinal nodal region (femoral triangle)', 'Lymph nodes', 'core'),
    (106, 'nodes_inguinal_left', 'Left inguinal nodal region (femoral triangle)', 'Lymph nodes', 'core'),
    (107, 'space_mesorectum', 'Mesorectum', 'Spaces', 'core'),
    (108, 'space_ischioanal_right', 'Right ischioanal fossa', 'Spaces', 'core'),
    (109, 'space_ischioanal_left', 'Left ischioanal fossa', 'Spaces', 'core'),
    (110, 'space_parametrium_right', 'Right parametrium', 'Spaces', 'core'),
    (111, 'space_parametrium_left', 'Left parametrium', 'Spaces', 'core'),
]
SKIP = set(a[2:] if a.startswith('--skip=') else '' for a in sys.argv)
SKIP = set(sum([a[7:].split(',') for a in sys.argv if a.startswith('--skip=')], []))
out = sg.copy(); labels = json.load(open(os.path.join(SITE, 'gyn_labels.json'))); byid = {l['id']: l for l in labels}
for i, key, name, cat, tier in NEW:
    if key in SKIP: print('skipped', key); continue
    m = new[key] & (out == 0); out[m] = i
    zz, yy, xx = np.where(out == i)
    print(key, i, len(zz), 'ml %.1f' % (len(zz) / 1000), 'z', zz.min(), zz.max(), 'y', yy.min(), yy.max(), 'x', xx.min(), xx.max())
    # centre: the voxel of the region nearest its centre of mass
    c = np.array([zz.mean(), yy.mean(), xx.mean()]); j = np.argmin((zz - c[0]) ** 2 + (yy - c[1]) ** 2 + (xx - c[2]) ** 2)
    f = [round(float(xx[j]) / nx, 4), round(float(yy[j]) / ny, 4), round(float(zz[j]) / nz, 4)]
    if i in byid: byid[i]['f'] = f
    else: labels.append({'id': i, 'key': key, 'name': name, 'cat': cat, 'f': f, 'tier': tier})
np.save('/tmp/gyn_new_seg.npy', out)
np.save('/tmp/gyn_fem.npy', (new['_fem_right'] | new['_fem_left']))
if '--write' in sys.argv:
    info = json.load(open(os.path.join(SITE, 'gyn_case.json')))
    raw = bytearray(gzip.decompress(base64.b64decode(open(os.path.join(SITE, info['seg'][0])).read())))
    off = int(round(struct.unpack_from('<f', raw, 108)[0])); assert len(raw) - off == out.size
    raw[off:] = out.astype(np.uint8).tobytes()
    open(os.path.join(SITE, info['seg'][0]), 'w').write(base64.b64encode(gzip.compress(bytes(raw), 9, mtime=0)).decode())
    json.dump(labels, open(os.path.join(SITE, 'gyn_labels.json'), 'w'), ensure_ascii=False)
    print('written')
