#!/usr/bin/env python3
"""Spaces and nodal regions for the male pelvis scan (`mpelvis`), drawn by geometry from the existing outlines.
Teaching approximations, NOT contours. Run from the repo root:  python3 tools/spaces/build_mpelvis.py [--write] [--skip=key,key]
Without --write it only saves the new label map to $OUT (default /tmp) for checking with tools/spaces/render.py.
Axes of the arrays: [z, y, x]; z up, y to the front, x to the patient's right (x high = right). 1 mm voxels."""
import sys, os, json, gzip, base64, struct
import numpy as np
from scipy import ndimage as ni
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'test_builder'))
import vol
SITE = vol.SITE; OUT = os.environ.get('OUT', '/tmp')
C = vol.case('mpelvis'); SG0 = C['sg']; HU = C['lut'][C['ct']].astype(np.int16); K = {k: o['id'] for k, o in C['byKey'].items()}
nz, ny, nx = SG0.shape
Z, Y, X = np.mgrid[0:nz, 0:ny, 0:nx].astype(np.int16)
def ball(r):
    g = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]; return (g ** 2).sum(0) <= r * r
def disc(r):
    g = np.mgrid[-r:r + 1, -r:r + 1]; return ((g ** 2).sum(0) <= r * r)[None]
XM = 185                                             # midline (pubic symphysis 184.5, sacrum 185.5)
SIDE = {'right': X > XM, 'left': X < XM}
def ids(*ks): return np.isin(SG0, [K[k] for k in ks])
fat = (HU > -200) & (HU < -25)
body = ni.binary_fill_holes(ni.binary_opening(HU > -400, disc(3)))
deep = ni.binary_erosion(body, disc(6))              # at least 6 mm under the skin
BONE = np.isin(SG0, range(1, 15))
MUSC = np.isin(SG0, range(44, 54))
# muscles with no outline (obturator internus, piriformis, pectineus, adductors...): bulky soft tissue with no label
BIG = ni.binary_opening((HU > 0) & (HU < 200) & (SG0 == 0), ball(4))
WALL = BONE | MUSC | BIG
def fatty(zone, r=3):
    """Fat inside the zone, closed so that small vessels and nodes in the fat are kept but organs and muscle are not."""
    f = fat & zone
    return (ni.binary_closing(f, ball(r)) & zone | f) & ~BIG
def clean(m, r=1, keep=1, small=300):
    m = ni.binary_opening(m, ball(r))
    lab, n = ni.label(m)
    if n == 0: return m
    sz = ni.sum(m, lab, range(1, n + 1)); order = np.argsort(sz)[::-1][:keep]
    return np.isin(lab, [o + 1 for o in order if sz[o] > small])
def geo(seed, mask, iters, r=1):
    """Spread the seed through the mask (geodesic dilation), worked in the bounding box of the mask to save time."""
    zz, yy, xx = np.where(mask); out = np.zeros_like(mask)
    if len(zz) == 0: return out
    b = tuple(slice(max(v.min() - 2, 0), v.max() + 3) for v in (zz, yy, xx))
    out[b] = ni.binary_dilation(seed[b] & mask[b], ball(r), iterations=iters, mask=mask[b]); return out
def medial_of(wall, s):
    """Voxels with no wall voxel further medial on the same row (i.e. inside the pelvic ring on that side)."""
    w = wall & SIDE[s]
    if s == 'right': m = np.cumsum(w, axis=2) == 0
    else: m = (np.cumsum(w[:, :, ::-1], axis=2) == 0)[:, :, ::-1]
    return m & SIDE[s]
new = {}

# ---- 1. Internal iliac vessels: the outlines are short drafts, so follow the bright arteries further by density ----
nearbone = ni.binary_dilation(BONE, ball(2))
ZLO_II = 92                                           # about the ischial spine / top of the femoral heads: where the branches leave the pelvis
for s in ('right', 'left'):
    seed = ids('internal_iliac_artery_' + s)
    ev = ids('external_iliac_vein_' + s)
    cand = (HU > 135) & (SG0 == 0) & ~nearbone & SIDE[s] & (np.abs(X - XM) > 14) & (Z >= ZLO_II) & (Z <= 170) & medial_of(BONE, s)
    lab, n = ni.label(cand | seed, structure=np.ones((3, 3, 3)))
    hit = np.unique(lab[seed]); tr = np.isin(lab, hit[hit > 0])
    # keep the posterior (pelvic side wall and sciatic notch) branches: at least 22 mm behind the external iliac vein
    evy = np.array([np.where(ev[z])[0].min() if ev[z].any() else -1 for z in range(nz)], float)
    good = evy >= 0; evy = np.interp(np.arange(nz), np.where(good)[0], evy[good])
    tr &= (Y <= evy[:, None, None] - 14) | seed
    lab, n = ni.label(tr, structure=np.ones((3, 3, 3))); hit = np.unique(lab[seed]); tr = np.isin(lab, hit[hit > 0])
    new['_ii_' + s] = tr
    print('internal iliac trace', s, int(tr.sum()), 'voxels, z', np.where(tr.any((1, 2)))[0].min(), np.where(tr.any((1, 2)))[0].max())

# ---- 2. Common, external and internal iliac nodal regions: 7 mm around artery and vein, cropped to the fat ----
groups = {}
for s in ('right', 'left'):
    groups['nodes_common_iliac_male_' + s] = ids('common_iliac_artery_' + s, 'common_iliac_vein_' + s)
    groups['nodes_external_iliac_male_' + s] = ids('external_iliac_artery_' + s, 'external_iliac_vein_' + s)
    groups['nodes_internal_iliac_male_' + s] = new['_ii_' + s]
gk = list(groups); D = np.stack([ni.distance_transform_edt(~groups[k]).astype(np.float32) for k in gk])
near = D.argmin(0); dmin = D.min(0); del D
ZTOP = int(np.where(ids('common_iliac_artery_right', 'common_iliac_artery_left').any((1, 2)))[0].max()) - 2   # aortic bifurcation
for n, k in enumerate(gk):
    s = k.rsplit('_', 1)[1]
    zone = (dmin <= 7) & (near == n) & (Z <= ZTOP)
    if 'external' in k: zone &= Z >= np.where(groups[k].any((1, 2)))[0].min()      # stop where the vessels become femoral (inguinal ligament)
    if 'internal' in k: zone &= (Z >= ZLO_II) & medial_of(BONE, s)
    m = fatty(zone, 3) & (SG0 == 0)
    new[k] = clean(m, 1, keep=2)

# ---- 3. Obturator nodal regions: the fat on the pelvic side wall (obturator internus) behind the external iliac vein ----
def canal_level(s):
    """Top of the obturator foramen: the highest slice where the hip bone, medial to the hip joint, is in two pieces (pubis and ischium)."""
    hip = ids('hip_' + s); fh = np.where(ids('femoral_head_' + s)); cx = fh[2].mean()
    for z in range(int(fh[0].max()), 20, -1):
        h = hip[z] & ((X[0] < cx) if s == 'right' else (X[0] > cx)) & (Y[0] > 70)
        lab, n = ni.label(h); big = [i for i in range(1, n + 1) if (lab == i).sum() > 60]
        if len(big) >= 2: return z
ZTOP_OB = 112                                         # about the top of obturator internus on this scan
for s in ('right', 'left'):
    zc = canal_level(s); print('obturator canal', s, 'z', zc)
    wall = WALL & SIDE[s] & (np.abs(X - XM) > 35)
    d = ni.distance_transform_edt(~wall)
    ev = ids('external_iliac_vein_' + s, 'femoral_vein_' + s); hip = ids('hip_' + s)
    yant = np.zeros(nz); ypost = np.zeros(nz)
    for z in range(zc, ZTOP_OB + 1):
        ys = np.where(ev[z])[0]; yant[z] = ys.mean() if len(ys) else yant[z - 1]
        col = hip[z] & (np.abs(X[0] - XM) > 40) & (np.abs(X[0] - XM) < 75) & (Y[0] > 40)
        ypost[z] = np.where(col)[0].min() if col.any() else ypost[z - 1]         # back edge of the bone behind the hip joint (front of the sciatic notch)
    ypost = np.minimum(ypost, yant - 12)
    zone = (d <= 18) & medial_of(BONE | MUSC, s) & (Z >= zc + 8) & (Z <= ZTOP_OB) & (Y <= yant[:, None, None]) & (Y >= ypost[:, None, None])
    taken = np.zeros_like(zone)
    for k in new:
        if not k.startswith('_'): taken |= new[k]
    new['nodes_obturator_male_' + s] = clean(fatty(zone, 3) & (SG0 == 0) & ~taken, 1)

# ---- 4. Presacral nodal region: about 1 cm of fat in front of S1 to S3, between the sacral foramina ----
sac = ids('sacrum'); mid = sac[:, :, XM - 4:XM + 5].any(2)
prof = [(z, np.where(mid[z])[0].max()) for z in range(nz - 1, -1, -1) if mid[z].any()]      # front of the sacrum in the midline, top down
i0 = int(np.argmax([y for z, y in prof])); prof = prof[i0:]                                  # the promontory is the most anterior point (this sacrum is steeply tilted)
arc = np.cumsum([0] + [np.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]) for i in range(1, len(prof))])
zprom = prof[0][0]; ZS3 = min(z for (z, y), a in zip(prof, arc) if a <= 72)                  # S1 to S3 taken as the first 72 mm along the front of the sacrum
print('sacral promontory z', zprom, 'bottom of S3 (estimate) z', ZS3)
front = np.where(sac.any(1), sac.shape[1] - 1 - np.argmax(sac[:, ::-1, :], axis=1), 9999)   # [z, x] most anterior sacral voxel
zone = (ni.distance_transform_edt(~sac) <= 10) & (Y > front[:, None, :]) & (np.abs(X - XM) <= 26) & (Z >= ZS3) & (Z <= zprom)
taken = np.zeros_like(zone)
for k in new:
    if not k.startswith('_'): taken |= new[k]
new['nodes_presacral_male'] = clean(fatty(zone, 3) & (SG0 == 0) & ~taken, 1)

# ---- 5. Inguinal (femoral triangle) nodal regions ----
ZBOT_ING = int(min(np.where(ids('ischial_tuberosity_right', 'ischial_tuberosity_left').any((1, 2)))[0].min(), 99))   # lower edge of the ischial tuberosities
for s in ('right', 'left'):
    seed = ids('femoral_artery_' + s, 'femoral_vein_' + s)
    zs = np.where(seed.any((1, 2)))[0].min(); ztop = np.where(seed.any((1, 2)))[0].max()
    cy, cx = [int(v.mean()) for v in np.where(seed[zs:zs + 3].any(0))]
    cand = (HU > 120) & (HU < 400) & (SG0 == 0) & deep & (Z <= zs + 1) & (np.abs(Y - cy) < 28) & (np.abs(X - cx) < 30) & ~nearbone
    cand = ni.binary_opening(cand, disc(1))
    lab, n = ni.label(cand | (seed & (Z <= zs + 3))); hit = np.unique(lab[seed & (Z <= zs + 3)])
    ves = (np.isin(lab, hit[hit > 0]) & (SG0 == 0)) | seed
    ves &= (Z >= ZBOT_ING) & (Z <= ztop)
    new['_fem_' + s] = ves & (SG0 == 0)
    med = -1 if s == 'right' else 1                  # 20 mm in front, 15 mm medial, 8 mm lateral, 4 mm behind the vessels
    k = np.zeros((1, 41, 33), bool)
    for dy in range(-4, 21):
        for dx in range(-16, 17):
            lat = dx * (-med)
            if -15 <= lat <= 8 and (dy / 20.0) ** 2 + (dx / 16.0) ** 2 <= 1.15: k[0, dy + 20, dx + 16] = True
    zone = ni.binary_dilation(ves, structure=k) & (Z >= ZBOT_ING) & (Z <= ztop) & deep
    taken = np.zeros_like(zone)
    for kk in new:
        if not kk.startswith('_'): taken |= new[kk]
    new['nodes_inguinal_male_' + s] = clean(fatty(zone, 3) & (SG0 == 0) & ~taken, 1)

# ---- 6. Ischioanal fossae: the fat between the anal canal and levator ani, obturator internus and gluteus maximus ----
ZBOT_IA = int(np.where(ids('anal_canal').any((1, 2)))[0].min())                              # anal verge (lower end of the anal canal outline)
ac = np.where(ids('anal_canal')); acy = ac[1].max()
for s in ('right', 'left'):
    gm = ids('gluteus_maximus_' + s); tub = np.where(ids('ischial_tuberosity_' + s))
    zone = medial_of(BONE | MUSC | BIG, s) & (Z >= ZBOT_IA) & (Z <= 66) & (Y <= acy + 12) & (Y >= tub[1].min() - 25) & (np.abs(X - XM) < 75) & deep
    f = fat & zone & (SG0 == 0)
    core = ni.binary_erosion(f, ball(3)) & (Z <= 45)
    lab, n = ni.label(core); sz = ni.sum(core, lab, range(1, n + 1)); core = lab == (np.argmax(sz) + 1)
    m = geo(core, ni.binary_erosion(f, ball(1)) | core, 60)   # spread through the fat, stopped by muscle and fascia
    m = ni.binary_closing(ni.binary_dilation(m, ball(1)) & f, ball(2)) & zone & (SG0 == 0) & (HU < 20)
    new['space_ischioanal_male_' + s] = clean(m, 1)

# ---- 7. Mesorectum: the fat around the rectum, reached from the rectal wall without crossing muscle or fascia ----
rect = ids('rectum_male'); zr = np.where(rect.any((1, 2)))[0]; ZR0, ZR1 = int(zr.min()) + 2, int(zr.max())
taken = np.zeros_like(rect)
for k in new:
    if not k.startswith('_'): taken |= new[k]
d = ni.distance_transform_edt(~rect)
ymaxr = np.array([np.where(rect[z])[0].max() if rect[z].any() else 0 for z in range(nz)])
MED = ni.binary_opening((HU > -10) & (SG0 == 0), ball(2))                                    # soft tissue more than about 4 mm thick: not mesorectal fat
zone = (d <= 18) & (Z >= ZR0) & (Z <= ZR1) & (np.abs(X - XM) < 50) & (Y <= ymaxr[:, None, None] + 6) & ~taken & (SG0 == 0)
f = fat & zone
m = geo(ni.binary_dilation(rect, ball(3)), f, 20)
m = (ni.binary_closing(m, ball(3)) & zone & ~MED) | m
new['space_mesorectum_male'] = clean(m, 1)

# ---- output ----
NEW = [  # id, key, name, cat, tier
    (54, 'nodes_common_iliac_male_right', 'Right common iliac nodal region', 'Lymph nodes', 'core'),
    (55, 'nodes_common_iliac_male_left', 'Left common iliac nodal region', 'Lymph nodes', 'core'),
    (56, 'nodes_external_iliac_male_right', 'Right external iliac nodal region', 'Lymph nodes', 'core'),
    (57, 'nodes_external_iliac_male_left', 'Left external iliac nodal region', 'Lymph nodes', 'core'),
    (58, 'nodes_internal_iliac_male_right', 'Right internal iliac nodal region', 'Lymph nodes', 'core'),
    (59, 'nodes_internal_iliac_male_left', 'Left internal iliac nodal region', 'Lymph nodes', 'core'),
    (60, 'nodes_obturator_male_right', 'Right obturator nodal region', 'Lymph nodes', 'core'),
    (61, 'nodes_obturator_male_left', 'Left obturator nodal region', 'Lymph nodes', 'core'),
    (62, 'nodes_presacral_male', 'Presacral nodal region', 'Lymph nodes', 'core'),
    (63, 'nodes_inguinal_male_right', 'Right inguinal nodal region (femoral triangle)', 'Lymph nodes', 'core'),
    (64, 'nodes_inguinal_male_left', 'Left inguinal nodal region (femoral triangle)', 'Lymph nodes', 'core'),
    (65, 'space_mesorectum_male', 'Mesorectum', 'Spaces', 'core'),
    (66, 'space_ischioanal_male_right', 'Right ischioanal fossa', 'Spaces', 'core'),
    (67, 'space_ischioanal_male_left', 'Left ischioanal fossa', 'Spaces', 'core'),
]
SKIP = set(sum([a[7:].split(',') for a in sys.argv if a.startswith('--skip=')], []))
out = SG0.copy(); labels = [l for l in json.load(open(os.path.join(SITE, 'mpelvis_labels.json'))) if l['id'] < 54]
for i, key, name, cat, tier in NEW:
    if key in SKIP or key not in new: print('skipped', key); continue
    m = new[key] & (out == 0); out[m] = i
    zz, yy, xx = np.where(out == i)
    print(key, i, 'ml %.1f' % (len(zz) / 1000), 'z', zz.min(), zz.max(), 'y', yy.min(), yy.max(), 'x', xx.min(), xx.max())
    c = np.array([zz.mean(), yy.mean(), xx.mean()]); j = np.argmin((zz - c[0]) ** 2 + (yy - c[1]) ** 2 + (xx - c[2]) ** 2)
    labels.append({'id': i, 'key': key, 'name': name, 'cat': cat, 'f': [round(float(xx[j]) / nx, 4), round(float(yy[j]) / ny, 4), round(float(zz[j]) / nz, 4)], 'tier': tier})
np.save(os.path.join(OUT, 'mpelvis_new_seg.npy'), out)
tr = np.zeros_like(out)
for k in new:
    if k.startswith('_'): tr[new[k]] = 200
np.save(os.path.join(OUT, 'mpelvis_traces.npy'), np.where(tr > 0, tr, 0).astype(np.uint8))
if '--write' in sys.argv:
    info = json.load(open(os.path.join(SITE, 'mpelvis_case.json')))
    raw = bytearray(gzip.decompress(base64.b64decode(open(os.path.join(SITE, info['seg'][0])).read())))
    off = int(round(struct.unpack_from('<f', raw, 108)[0])); assert len(raw) - off == out.size
    raw[off:] = out.astype(np.uint8).tobytes()
    open(os.path.join(SITE, info['seg'][0]), 'w').write(base64.b64encode(gzip.compress(bytes(raw), 9, mtime=0)).decode())
    json.dump(labels, open(os.path.join(SITE, 'mpelvis_labels.json'), 'w'), indent=0, ensure_ascii=False)   # same layout as before, so the diff is small
    print('written')
