#!/usr/bin/env python3
"""Nodal levels and spaces for the head and neck scan (`headneck`), drawn by geometry from the existing outlines.
Teaching approximations, NOT contours. Run from the repo root:  python3 tools/spaces/build_headneck.py [--write] [--skip=key,key]
Without --write it only saves the new label map to $OUT (default /tmp) for checking with tools/spaces/render.py.
Boundaries follow the 2013 consensus on neck node levels (Gregoire et al, Radiother Oncol 2014;110:172-181), in our own words.
Axes of the arrays: [z, y, x]; z up, y to the front, x to the patient's right (x high = right). Cubic voxels (size read from the scan)."""
import sys, os, json, gzip, base64, struct
import numpy as np
from scipy import ndimage as ni
from skimage.morphology import convex_hull_image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'test_builder'))
import vol
SITE = vol.SITE; OUT = os.environ.get('OUT', '/tmp')
C = vol.case('headneck'); SG0 = np.where((C['sg'] >= 96) & (C['sg'] <= 107), 0, C['sg']).astype(np.uint8);   # drop levels drawn by an earlier run
HU = C['lut'][C['ct']].astype(np.int16); K = {k: o['id'] for k, o in C['byKey'].items()}
nz, ny, nx = SG0.shape; MM = float(C['pix'][0])
def vx(mm): return int(round(mm / MM))
Z, Y, X = np.mgrid[0:nz, 0:ny, 0:nx].astype(np.int16)
def ball(r):
    g = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]; return (g ** 2).sum(0) <= r * r
def disc(r):
    g = np.mgrid[-r:r + 1, -r:r + 1]; return ((g ** 2).sum(0) <= r * r)[None]
def ids(*ks): return np.isin(SG0, [K[k] for k in ks])
def zr(m):
    z = np.where(m.any((1, 2)))[0]; return int(z.min()), int(z.max())
# midline on each slice: the centre of the spinal cord (the head is a little tilted)
cord = ids('spinal_cord'); cz = [z for z in range(nz) if cord[z].any()]
XMID = np.interp(np.arange(nz), cz, [np.where(cord[z])[1].mean() for z in cz])[:, None, None]
SIDE = {'right': X > XMID, 'left': X < XMID}
fat = (HU > -200) & (HU < -20)
body = ni.binary_fill_holes(ni.binary_opening(HU > -400, disc(3)))
deep = ni.binary_erosion(body, disc(vx(3)))           # at least 3 mm under the skin
BIG = ni.binary_opening((HU > 0) & (HU < 250) & (SG0 == 0), ball(5))   # bulky soft tissue with no outline (muscles such as splenius, posterior digastric, mylohyoid)
AIR = HU < -300
def fatty(zone, r=3):
    """Fat inside the zone, closed so that small vessels and nodes in the fat are kept but muscle is not."""
    f = fat & zone
    return (ni.binary_closing(f, ball(r)) & zone | f) & ~BIG & ~AIR
def clean(m, r=1, keep=1, small=300):
    m = ni.binary_opening(m, ball(r))
    lab, n = ni.label(m)
    if n == 0: return m
    sz = ni.sum(m, lab, range(1, n + 1)); order = np.argsort(sz)[::-1][:keep]
    return np.isin(lab, [o + 1 for o in order if sz[o] > small])
def hull(m, z0, z1):
    out = np.zeros_like(m)
    for z in range(max(z0, 0), min(z1, nz - 1) + 1):
        if m[z].sum() > 3: out[z] = convex_hull_image(m[z])
    return out
def edge(m, axis, fn):
    """Per slice, the min or max coordinate of the mask along x (axis=2) or y (axis=1); gaps filled from the nearest slice."""
    v = np.full(nz, np.nan)
    for z in range(nz):
        w = np.where(m[z])
        if len(w[0]): v[z] = fn(w[axis - 1])
    ok = ~np.isnan(v)
    return np.interp(np.arange(nz), np.where(ok)[0], v[ok])[:, None, None]
new = {}
def taken():
    t = np.zeros(SG0.shape, bool)
    for k in new:
        if not k.startswith('_'): t |= new[k]
    return t

# ---- levels in the height of the neck (flat planes; see the notes for what each plane is) ----
hy = ids('hyoid'); hb = hy & (Y >= np.where(hy)[1].max() - vx(8))       # body of the hyoid: taken as the front 8 mm of the outline (its middle is not outlined)
Z_HY_LO, Z_HY_HI = zr(hb)
Z_CRIC_LO = zr(ids('cricoid_cartilage'))[0]
Z_MAN = zr(ids('sternum'))[1]                                            # top of the manubrium
Z_IVA_LO = Z_MAN + vx(20)                                                # 2 cm above the manubrium
c1 = ids('vertebrae_C1')
Z_C1TP = {s: zr(c1 & SIDE[s] & (np.abs(X - XMID) > vx(24)))[0] for s in SIDE}   # lower edge of the transverse process of C1
Z_C1_HI = zr(c1 & (np.abs(X - XMID) < vx(6)) & (Y > edge(cord, 1, np.max)))[1]  # top of the anterior arch of C1
Z_CLAV = max(zr(ids('clavicula_right'))[1], zr(ids('clavicula_left'))[1])
Z_V_LO = min(Z_CLAV + vx(10), Z_CRIC_LO)                                                        # lower edge of the cricoid (Va only) or 1 cm above the clavicles, whichever is lower
print('hyoid body z', Z_HY_LO, Z_HY_HI, 'cricoid lower edge', Z_CRIC_LO, 'manubrium top', Z_MAN, 'C1 transverse process', Z_C1TP, 'C1 arch top', Z_C1_HI, 'level V lower end', Z_V_LO)

# ---- 1. Levels II, III and IVa: the fat deep to sternocleidomastoid around the carotid and the internal jugular vein ----
for s in ('right', 'left'):
    scm = ids('sternocleidomastoid_' + s)
    car = ids('common_carotid_artery_' + s, 'internal_carotid_artery_' + s); ijv = ids('internal_jugular_vein_' + s)
    ves = ni.binary_dilation(car | ijv, ball(vx(4)))
    gl = ids('submandibular_gland_' + s); glb = gl & (Y <= edge(gl, 1, np.min) + 4) & (Z > Z_HY_LO)   # back edge of the submandibular gland: front limit of level II
    zone = hull(scm | ves | glb, Z_IVA_LO, Z_C1TP[s])
    if s == 'right': zone &= X >= edge(car, 2, np.min)                   # not medial to the medial edge of the carotid
    else: zone &= X <= edge(car, 2, np.max)
    zone &= Y >= edge(scm, 1, np.min)                                    # not behind the back edge of sternocleidomastoid
    # this patient is slim, with little fat round the vessels: take everything in the compartment that has no outline, except bulky muscle and bone
    m = zone & deep & (SG0 == 0) & (HU > -200) & (HU < 350) & ~BIG
    m = ni.binary_closing(m, ball(2)) & zone & deep & (SG0 == 0) & ~BIG & ~AIR
    m = clean(m, 2, keep=1)
    new['nodes_level2_' + s] = m & (Z > Z_HY_LO) & (Z <= Z_C1TP[s])
    new['nodes_level3_' + s] = m & (Z > Z_CRIC_LO) & (Z <= Z_HY_LO)
    new['nodes_level4_' + s] = m & (Z >= Z_IVA_LO) & (Z <= Z_CRIC_LO)

# ---- 2. Level V: the fat of the posterior triangle, behind sternocleidomastoid and in front of trapezius ----
for s in ('right', 'left'):
    scm = ids('sternocleidomastoid_' + s); tr = ids('trapezius_' + s)
    floor = ids('levator_scapulae_' + s, 'middle_scalene_' + s, 'posterior_scalene_' + s)
    zone = hull(scm | tr | floor, Z_V_LO, Z_HY_HI)
    zone &= Y >= edge(tr, 1, np.max) - vx(4)                             # in front of the front edge of trapezius
    zone &= Y <= edge(scm, 1, np.min) + vx(8)                            # behind the back edge of sternocleidomastoid (with a little overlap under the muscle)
    lev = ids('levator_scapulae_' + s)
    zone &= Y >= edge(lev, 1, np.mean) - vx(6)                           # not behind levator scapulae (the fat under trapezius at the back of the neck is not level V)
    zone &= SIDE[s] & (np.abs(X - XMID) > vx(30))
    m = fatty(zone & deep & (SG0 == 0) & ~taken(), 4) & (SG0 == 0) & ~taken()
    new['nodes_level5_' + s] = clean(m, 1, keep=1) & (Z >= Z_V_LO) & (Z <= Z_HY_HI)

# ---- 3. Level Ib: the fat around the submandibular gland, inside the mandible and lateral to the anterior belly of digastric ----
for s in ('right', 'left'):
    gl = ids('submandibular_gland_' + s); dg = ids('digastric_' + s); man = ids('mandible') & SIDE[s]; pl = ids('platysma_' + s)
    ztop = zr(gl)[1]
    zone = hull(gl | dg | (pl & (Y >= edge(gl, 1, np.min))), Z_HY_LO, ztop)
    zone |= ni.binary_dilation(gl, ball(vx(5))) & (Z >= Z_HY_LO) & (Z <= ztop)
    zone &= Y >= edge(gl, 1, np.min)                                     # not behind the back edge of the gland
    if s == 'right': zone &= X >= edge(dg, 2, np.max)                    # lateral to the lateral edge of the anterior belly of digastric
    else: zone &= X <= edge(dg, 2, np.min)
    zone &= SIDE[s]
    m = fatty(zone & deep & (SG0 == 0) & ~taken(), 2) & (SG0 == 0) & ~taken()
    new['nodes_level1b_' + s] = clean(m, 1, keep=1)

# ---- 4. Level Ia (between the anterior bellies of digastric, below mylohyoid) was tried and left out: on this slim patient there is
#         almost no fat there to mark, and mylohyoid is not outlined, so the roof could not be set. ----

# ---- 5. Level VIIa (lateral retropharyngeal nodes): in front of longus capitis and colli, medial to the internal carotid ----
con = ids('pharyngeal_constrictors'); air = ids('nasopharynx', 'oropharynx', 'hypopharynx')
for s in ('right', 'left'):
    pv = ids('prevertebral_' + s); ica = ids('internal_carotid_artery_' + s)
    front = np.where(pv.any(1), ny - 1 - np.argmax(pv[:, ::-1, :], axis=1), -1)[:, None, :]      # [z, x] front surface of the muscle
    if s == 'right':
        lat = edge(pv, 2, np.max); zone = (X >= lat - vx(5)) & (X <= edge(ica, 2, np.min) - 1)
    else:
        lat = edge(pv, 2, np.min); zone = (X <= lat + vx(5)) & (X >= edge(ica, 2, np.max) + 1)
    # columns lateral to the muscle take the front surface at its lateral edge
    fr = front.astype(np.float32).copy()
    for z in range(nz):
        row = fr[z, 0]; w = np.where(row >= 0)[0]
        if len(w): row[row < 0] = row[w.max() if s == 'right' else w.min()]
    zone &= (Y > fr - vx(2)) & (Y <= fr + vx(5)) & (fr >= 0)
    zone &= (Z >= Z_HY_HI) & (Z <= Z_C1_HI)
    m = zone & (SG0 == 0) & (HU > -200) & (HU < 110) & ~ni.binary_dilation(air, ball(2)) & ~taken()
    new['nodes_level7a_' + s] = clean(m, 1, keep=1, small=100)

# ---- 6. Parapharyngeal space was tried and left out: its fat lies at the level of the dental streaks and of the part of the scan
#         rebuilt from sagittal images only, and it could not be traced reliably. ----

# ---- output ----
NEW = [  # id, key, name, cat, tier
    (96, 'nodes_level1b_right', 'Right level Ib (submandibular nodes)', 'Lymph nodes', 'core'),
    (97, 'nodes_level1b_left', 'Left level Ib (submandibular nodes)', 'Lymph nodes', 'core'),
    (98, 'nodes_level2_right', 'Right level II (upper jugular nodes)', 'Lymph nodes', 'core'),
    (99, 'nodes_level2_left', 'Left level II (upper jugular nodes)', 'Lymph nodes', 'core'),
    (100, 'nodes_level3_right', 'Right level III (middle jugular nodes)', 'Lymph nodes', 'core'),
    (101, 'nodes_level3_left', 'Left level III (middle jugular nodes)', 'Lymph nodes', 'core'),
    (102, 'nodes_level4_right', 'Right level IVa (lower jugular nodes)', 'Lymph nodes', 'core'),
    (103, 'nodes_level4_left', 'Left level IVa (lower jugular nodes)', 'Lymph nodes', 'core'),
    (104, 'nodes_level5_right', 'Right level V (posterior triangle nodes)', 'Lymph nodes', 'core'),
    (105, 'nodes_level5_left', 'Left level V (posterior triangle nodes)', 'Lymph nodes', 'core'),
    (106, 'nodes_level7a_right', 'Right level VIIa (retropharyngeal nodes)', 'Lymph nodes', 'core'),
    (107, 'nodes_level7a_left', 'Left level VIIa (retropharyngeal nodes)', 'Lymph nodes', 'core'),
]
SKIP = set(sum([a[7:].split(',') for a in sys.argv if a.startswith('--skip=')], []))
out = SG0.copy(); labels = [l for l in json.load(open(os.path.join(SITE, 'headneck_labels.json'))) if not 96 <= l['id'] <= 107]
for i, key, name, cat, tier in NEW:
    if key in SKIP or key not in new or not new[key].any(): print('skipped', key); continue
    m = new[key] & (out == 0); out[m] = i
    zz, yy, xx = np.where(out == i)
    print(key, i, 'ml %.1f' % (len(zz) * MM ** 3 / 1000), 'z', zz.min(), zz.max(), 'y', yy.min(), yy.max(), 'x', xx.min(), xx.max())
    c = np.array([zz.mean(), yy.mean(), xx.mean()]); j = np.argmin((zz - c[0]) ** 2 + (yy - c[1]) ** 2 + (xx - c[2]) ** 2)
    labels.append({'id': i, 'key': key, 'name': name, 'cat': cat, 'f': [round(float(xx[j]) / nx, 4), round(float(yy[j]) / ny, 4), round(float(zz[j]) / nz, 4)], 'tier': tier})
np.save(os.path.join(OUT, 'headneck_new_seg.npy'), out)
if '--write' in sys.argv:
    info = json.load(open(os.path.join(SITE, 'headneck_case.json')))
    raw = bytearray(gzip.decompress(base64.b64decode(open(os.path.join(SITE, info['seg'][0])).read())))
    off = int(round(struct.unpack_from('<f', raw, 108)[0])); assert len(raw) - off == out.size
    assert (out[SG0 > 0] == SG0[SG0 > 0]).all()                            # existing outlines are untouched
    raw[off:] = out.astype(np.uint8).tobytes()
    open(os.path.join(SITE, info['seg'][0]), 'w').write(base64.b64encode(gzip.compress(bytes(raw), 9, mtime=0)).decode())
    json.dump(labels, open(os.path.join(SITE, 'headneck_labels.json'), 'w'), ensure_ascii=False)
    print('written')
