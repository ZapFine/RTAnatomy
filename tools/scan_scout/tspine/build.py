"""Split TotalSegmentator thoracic vertebrae into parts by geometry and assemble the tspine label map.
Adapted from ../build_lspine.py. Works on the working grid made by grid.py (array axes: x = patient left +, y = posterior +, z = superior +).
Adds costovertebral joints (rib head against the bodies and disc) and costotransverse joints (rib tubercle against the transverse process)."""
import os, json, numpy as np, nibabel as nib
from scipy import ndimage as ndi
W = '/root/w'
ct_im = nib.load(f'{W}/nii/work.nii.gz'); ct = np.asarray(ct_im.dataobj).astype(np.int16)
sx, sy, sz = [abs(float(v)) for v in ct_im.header.get_zooms()[:3]]
NX, NY, NZ = ct.shape
def ld(name):
    p = f'{W}/seg/work/{name}.npy'
    if not os.path.exists(p): print('missing', name); return np.zeros(ct.shape, bool)
    return np.unpackbits(np.load(p), count=ct.size).reshape(ct.shape).astype(bool)
VN = [f'T{i}' for i in range(1, 13)]
V = {n: ld('vertebrae_' + n) for n in VN + ['C7', 'L1']}
allv = np.zeros(ct.shape, bool)
for n in V: allv |= V[n]
cord = ld('spinal_cord')
zz = np.arange(NZ); cx = np.full(NZ, np.nan); cy = np.full(NZ, np.nan)
for z in range(NZ):
    m = cord[:, :, z]
    if m.sum() > 20: xs, ys = np.where(m); cx[z] = xs.mean(); cy[z] = ys.mean()
ok = ~np.isnan(cx); cx = np.interp(zz, zz[ok], cx[ok]); cy = np.interp(zz, zz[ok], cy[ok])
cx = ndi.uniform_filter1d(cx, 15, mode='nearest'); cy = ndi.uniform_filter1d(cy, 15, mode='nearest')
X, Y, Z = np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing='ij', sparse=True)
U = np.ascontiguousarray(np.broadcast_to((X - cx[None, None, :]) * sx, ct.shape), dtype=np.float32)      # mm, + = patient left
VV = np.ascontiguousarray(np.broadcast_to(-(Y - cy[None, None, :]) * sy, ct.shape), dtype=np.float32)   # mm, + = anterior
A = np.abs(U)
class Parts(dict):
    def __setitem__(self, k, m):
        if not m.any(): return
        b = np.where(m); sl = tuple(slice(int(b[i].min()), int(b[i].max()) + 1) for i in range(3))
        dict.__setitem__(self, k, (sl, m[sl].copy()))
    def __getitem__(self, k):
        sl, sub = dict.__getitem__(self, k); o = np.zeros(ct.shape, bool); o[sl] = sub; return o
    def get(self, k, d=None): return self[k] if k in self else d
parts = Parts()
def ring(m):
    rxs, yas, yps = [], [], []
    for z in np.where(m.any((0, 1)))[0]:
        s = m[:, :, z]; ix = int(round(cx[z])); iy = int(round(cy[z]))
        row = s[:, iy]; col = s[ix, :]
        l = np.where(row[ix:])[0]; r = np.where(row[:ix][::-1])[0]
        a = np.where(col[:iy][::-1])[0]; p = np.where(col[iy:])[0]
        if len(l) and len(r) and l[0] * sx < 20 and r[0] * sx < 20: rxs.append((l[0] + r[0]) / 2 * sx)
        if len(a) and a[0] * sy < 16: yas.append(a[0] * sy)
        if len(p) and p[0] * sy < 20: yps.append(p[0] * sy)
    f = lambda v, d: float(np.median(v)) if len(v) > 2 else d
    return f(rxs, 8.5), f(yas, 7.0), f(yps, 7.0)
def side(m, s): return m & ((U > 0) if s == 'left' else (U <= 0))
def dil(m, mm):
    if not m.any(): return m
    b = np.where(m); sl = tuple(slice(max(0, b[i].min() - 8), b[i].max() + 9) for i in range(3))
    d = ndi.distance_transform_edt(~m[sl], sampling=(sx, sy, sz)) <= mm
    o = np.zeros(m.shape, bool); o[sl] = d; return o
info = {}
TW = {'T1': 8.0, 'T2': 7.0, 'T3': 6.5, 'T4': 6.0, 'T5': 6.0, 'T6': 6.0, 'T7': 6.0, 'T8': 6.5, 'T9': 7.0, 'T10': 7.5, 'T11': 8.0, 'T12': 8.5}   # pedicle outer edge beyond the canal wall, mm
for n in VN:
    m = V[n]
    if not m.any(): print('no vertebra', n); continue
    rx, ya, yp = ring(m); print(n, 'rx %.1f ya %.1f yp %.1f vox %d' % (rx, ya, yp, m.sum()))
    ws = []
    for z in np.where(m.any((0, 1)))[0]:
        band = m[:, :, z] & (VV[:, :, z] > ya + 4) & (VV[:, :, z] < ya + 10)
        if band.sum() > 40: ws.append(np.percentile(A[:, :, z][band], 97))
    wb = float(np.percentile(ws, 40)) if ws else rx + 6
    bodyz = m & (((VV >= ya - 0.7) & (A <= wb + 1.5)) | (VV >= ya + 3.0))
    spin = m & (VV < -(yp + 3.0)) & (A < 4.5 + 0.4 * (-VV - yp - 3.0))
    lat = m & ~bodyz & ~spin
    ped = lat & (VV >= 0.1 * ya) & (A < rx + TW[n])
    zp = np.where(ped.any((0, 1)))[0]
    zlo, zhi = (np.percentile(np.where(ped)[2], 4), np.percentile(np.where(ped)[2], 96)) if len(zp) else (0, 0)
    # thoracic transverse processes run back and out from the pedicle-lamina junction
    trn = lat & ~ped & (A >= rx + TW[n] + 1.0) & (VV > -18.0)
    post = lat & ~ped & ~trn
    sup = post & (A > rx - 3.0) & (Z >= zlo + 0.35 * (zhi - zlo))
    inf = post & (A > 4.0) & (Z < zlo - 1.0)
    art = sup | inf
    lam = post & ~art
    info[n] = (rx, ya, yp, wb, float(zlo), float(zhi))
    parts[f'body_{n}'] = bodyz | (lat & ~ped & ~trn & ~post); parts[f'lamina_{n}'] = lam; parts[f'spinous_{n}'] = spin
    for s in ('right', 'left'):
        parts[f'pedicle_{n}_{s}'] = side(ped, s); parts[f'transverse_{n}_{s}'] = side(trn, s); parts[f'articular_{n}_{s}'] = side(art, s)
RIB = {s: {i: ld(f'rib_{s}_{i}') for i in range(1, 13)} for s in ('right', 'left')}
# TotalSegmentator often stops the ribs short of the spine on this scan: grow each rib medially through unlabelled bone (> 150 HU) near the spine
from skimage.segmentation import watershed
near = (A < 65.0) & (VV > -40.0) & (VV < 15.0)   # rib heads sit at the back half of the bodies: do not grow along their sides
cand = (ct > 150) & ~allv & near
cand = ndi.binary_closing(cand, np.ones((3, 3, 3), bool)) & ~allv & near
mk = np.zeros(ct.shape, np.int32); RL = []
for s in RIB:
    for i in RIB[s]:
        RL.append((s, i)); mk[RIB[s][i] & near] = len(RL)
mask = cand | (mk > 0)
grown = watershed(np.zeros(ct.shape, np.uint8), mk, mask=mask)
for j, (s, i) in enumerate(RL, 1):
    g = (grown == j) & side(np.ones(ct.shape, bool), s)
    lab, k = ndi.label(g)
    if k:   # keep only the pieces joined to the original rib
        keep = np.unique(lab[RIB[s][i] & g]); keep = keep[keep > 0]; g = np.isin(lab, keep)
    add = g & ~RIB[s][i]
    if add.any(): print('rib', s, i, 'grown by %.2f cc' % (add.sum() * sx * sy * sz / 1000))
    RIB[s][i] = RIB[s][i] | g
allrib = np.zeros(ct.shape, bool)
for s in RIB:
    for i in RIB[s]: allrib |= RIB[s][i]
bone_any = allv | allrib | (ct > 250) & dil(allv, 2.0)
for a, b in zip(['C7'] + VN, VN + ['L1']):
    if a not in info and b not in info: continue
    if a in info and b in info:
        rx = info[a][0]; ya = info[a][1]
        for s in ('right', 'left'):
            au = parts.get(f'articular_{a}_{s}'); al = parts.get(f'articular_{b}_{s}')
            if au is not None and al is not None:
                j = dil(au, 2.0) & dil(al, 2.0)
                if j.sum() * sx * sy * sz > 25: parts[f'facet_{a}_{b}_{s}'] = j
            pu = parts.get(f'pedicle_{a}_{s}'); pl = parts.get(f'pedicle_{b}_{s}')
            if pu is None or pl is None: continue
            zhi_f = np.percentile(np.where(pu)[2], 12); zlo_f = np.percentile(np.where(pl)[2], 90)
            f = (Z >= zlo_f) & (Z <= zhi_f) & (A > rx + 0.5) & (A < rx + TW[a] + 1.0) & (VV > -3.0) & (VV < ya + 3.0) & (ct < 200) & ~bone_any & ~cord
            f = side(f, s); f = ndi.binary_opening(f, np.ones((2, 2, 2), bool))
            lab, k = ndi.label(f)
            if k:
                sizes = ndi.sum(f, lab, range(1, k + 1)); parts[f'foramen_{a}_{b}_{s}'] = lab == (int(np.argmax(sizes)) + 1)
    bu = parts.get(f'body_{a}') if a in info else V[a]; bl = parts.get(f'body_{b}') if b in info else V[b]
    if bu is None or bl is None or not bu.any() or not bl.any(): continue
    if a not in info: bu = bu & (VV >= info[b][1] - 1)       # C7: body part only (front of the canal)
    if b not in info: bl = bl & (VV >= info[a][1] - 1)       # L1: body part only
    zu = np.where(bu.any(2), bu.argmax(2), -1)
    zl = np.where(bl.any(2), NZ - 1 - bl[:, :, ::-1].argmax(2), -1)
    both = (zu >= 0) & (zl >= 0) & (zu > zl) & ((zu - zl) * sz < 16)
    d = both[:, :, None] & (Z > zl[:, :, None]) & (Z < zu[:, :, None]) & ~bone_any & (ct < 250)
    d = ndi.binary_opening(d, np.ones((3, 3, 1), bool))
    lab, k = ndi.label(d)
    if k: sizes = ndi.sum(d, lab, range(1, k + 1)); d = lab == (int(np.argmax(sizes)) + 1)
    parts[f'disc_{a}_{b}'] = d
# rib joints: head against the bodies (and disc) of its own vertebra and the one above; tubercle against its own transverse process (ribs 1 to 10)
for i in range(1, 13):
    n = f'T{i}'; up = f'T{i-1}' if i > 1 else 'C7'
    if n not in info: continue
    for s in ('right', 'left'):
        r = RIB[s][i]
        if not r.any(): continue
        # whole vertebra masks: the costal facets lie where body meets pedicle, which the geometric split may give to either part
        rxn = info[n][0]
        bodies = side(V[n], s)
        if i not in (1, 10, 11, 12):
            if up in V: bodies |= side(V[up], s)
            dk = parts.get(f'disc_{up}_{n}')
            if dk is not None: bodies |= side(dil(dk, 1.0), s)
        j = dil(r, 1.3) & dil(bodies & (VV > -3.0), 1.3) & ~cord & (VV > -4.0) & (VV < 15.0) & (A > rxn) & ~allv   # the joint space plus the rim of the rib head
        if j.sum() * sx * sy * sz > 15: parts[f'costovertebral_{n}_{s}'] = j
        else: print('no costovertebral', n, s, j.sum())
        if i <= 10:
            tp = side(V[n], s) & (VV <= -3.0) & (A > rxn + 4.0)
            j = dil(r, 1.3) & dil(tp, 1.3) & (VV <= -2.0) & ~allv
            if j.sum() * sx * sy * sz > 15: parts[f'costotransverse_{n}_{s}'] = j
            else: print('no costotransverse', n, s, j.sum())
canal = dil(cord, 2.6) & ~cord & (ct < 200) & ~bone_any
other = Parts()
OK = ['aorta', 'esophagus', 'trachea', 'heart', 'autochthon_right', 'autochthon_left']   # 8-bit label map: room for only a few non-spine outlines
for k in OK: other[k] = ld(k)
for sd in ('right', 'left'):
    lu = np.zeros(ct.shape, bool)
    for lobe in (['upper', 'middle', 'lower'] if sd == 'right' else ['upper', 'lower']): lu |= ld(f'lung_{lobe}_lobe_{sd}')
    other[f'lung_{sd}'] = lu
for s in RIB:
    for i in RIB[s]: other[f'rib_{s}_{i}'] = RIB[s][i]
for n in ('C7', 'L1'): other[f'vertebrae_{n}'] = V[n]
k2id = {}; nxt = [1]
out = np.zeros(ct.shape, np.uint8)
def paint(k, m, over=True):
    if m is None or not m.any(): return
    if k not in k2id: k2id[k] = nxt[0]; nxt[0] += 1
    if over: out[m] = k2id[k]
    else: out[m & (out == 0)] = k2id[k]
# vertebral parts first (ids 1..), then joints, then the rest
order = [k for k in parts if not k.startswith(('disc_', 'foramen_', 'facet_', 'costo'))] + [k for k in parts if k.startswith(('facet_', 'foramen_', 'disc_', 'costo'))]
for k in order: k2id[k] = nxt[0]; nxt[0] += 1
k2id['canal'] = nxt[0]; nxt[0] += 1; k2id['spinal_cord'] = nxt[0]; nxt[0] += 1
bone_keys = [k for k in other if k.split('_')[0] in ('rib', 'vertebrae')]
for k in other:
    if k not in bone_keys: paint(k, other[k], over=False)
for k in bone_keys: paint(k, other[k])
paint('spinal_cord', cord); paint('canal', canal)
for k in parts:
    if k.startswith(('disc_', 'foramen_')): paint(k, parts[k])
for k in parts:
    if not k.startswith(('disc_', 'foramen_', 'facet_', 'costo')): paint(k, parts[k])
for k in parts:
    if k.startswith(('facet_', 'costo')): paint(k, parts[k])
nib.save(nib.Nifti1Image(out, ct_im.affine), f'{W}/seg/labels.nii.gz')
json.dump(k2id, open(f'{W}/seg/k2id.json', 'w'))
cnt = np.bincount(out.ravel(), minlength=256)
vv = sx * sy * sz / 1000
print(len(k2id), 'keys; max id', max(k2id.values())); assert max(k2id.values()) < 256
for k in sorted(k2id, key=lambda k: k2id[k]): print(k2id[k], k, round(float(cnt[k2id[k]]) * vv, 1), end=' | ')
