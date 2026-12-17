"""Split TotalSegmentator lumbar vertebrae into parts by geometry and assemble the lspine label map.
Works on the working grid made by grid.py (array axes: x = patient left +, y = posterior +, z = superior +)."""
import os, json, numpy as np, nibabel as nib
from scipy import ndimage as ndi
W = '/home/claude/work'
ct_im = nib.load(f'{W}/nii/work.nii.gz'); ct = np.asarray(ct_im.dataobj).astype(np.int16)
sx, sy, sz = [abs(float(v)) for v in ct_im.header.get_zooms()[:3]]
NX, NY, NZ = ct.shape
def ld(name):
    p = f'{W}/seg/work/{name}.npy'
    if not os.path.exists(p): print('missing', name); return np.zeros(ct.shape, bool)
    return np.unpackbits(np.load(p), count=ct.size).reshape(ct.shape).astype(bool)
VN = ['T12', 'L1', 'L2', 'L3', 'L4', 'L5']
V = {n: ld('vertebrae_' + n) for n in VN}
sac = ld('sacrum') | ld('vertebrae_S1')   # TotalSegmentator labels S1 separately: the site's 'sacrum' is both
allv = sac.copy()
for n in VN + ['T11', 'T10', 'S1']: allv |= (V[n] if n in V else ld('vertebrae_' + n))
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
        if len(l) and len(r) and l[0] * sx < 22 and r[0] * sx < 22: rxs.append((l[0] + r[0]) / 2 * sx)
        if len(a) and a[0] * sy < 16: yas.append(a[0] * sy)
        if len(p) and p[0] * sy < 20: yps.append(p[0] * sy)
    f = lambda v, d: float(np.median(v)) if len(v) > 2 else d
    return f(rxs, 11.0), f(yas, 8.0), f(yps, 8.0)
def side(m, s): return m & ((U > 0) if s == 'left' else (U <= 0))
info = {}
TW = {'T12': 9.0, 'L1': 10.0, 'L2': 10.5, 'L3': 11.0, 'L4': 11.5, 'L5': 13.0}   # pedicle outer edge beyond the canal wall, mm
for n in VN:
    m = V[n]
    if not m.any(): print('no vertebra', n); continue
    rx, ya, yp = ring(m); print(n, 'rx %.1f ya %.1f yp %.1f vox %d' % (rx, ya, yp, m.sum()))
    # body: in front of the canal's front wall
    ws = []
    for z in np.where(m.any((0, 1)))[0]:
        band = m[:, :, z] & (VV[:, :, z] > ya + 4) & (VV[:, :, z] < ya + 10)
        if band.sum() > 60: ws.append(np.percentile(A[:, :, z][band], 97))
    wb = float(np.percentile(ws, 40)) if ws else rx + 8
    bodyz = m & (((VV >= ya - 0.7) & (A <= wb + 1.5)) | (VV >= ya + 3.0))
    spin = m & (VV < -(yp + 3.0)) & (A < 5.0 + 0.5 * (-VV - yp - 3.0))
    lat = m & ~bodyz & ~spin
    ped = lat & (VV >= 0.1 * ya) & (A < rx + TW[n])
    # pedicle height range
    zp = np.where(ped.any((0, 1)))[0]
    zlo, zhi = (np.percentile(np.where(ped)[2], 4), np.percentile(np.where(ped)[2], 96)) if len(zp) else (0, 0)
    trn = lat & ~ped & (A >= rx + TW[n]) & (((VV > -6.0) | (A > rx + TW[n] + 6.0)) if n != 'T12' else (VV > -14.0))
    post = lat & ~ped & ~trn
    # superior articular process: lateral, at and above the pedicle; inferior: below the pedicle, lateral part of the arch
    sup = post & (A > rx - 2.0) & (Z >= zlo + 0.35 * (zhi - zlo))
    inf = post & (A > 6.0) & (Z < zlo - 1.0)
    art = sup | inf
    lam = post & ~art
    info[n] = (rx, ya, yp, wb, float(zlo), float(zhi))
    parts[f'body_{n}'] = bodyz | (lat & ~ped & ~trn & ~post); parts[f'lamina_{n}'] = lam; parts[f'spinous_{n}'] = spin
    for s in ('right', 'left'):
        parts[f'pedicle_{n}_{s}'] = side(ped, s); parts[f'transverse_{n}_{s}'] = side(trn, s); parts[f'articular_{n}_{s}'] = side(art, s)
def dil(m, mm):
    if not m.any(): return m
    b = np.where(m); sl = tuple(slice(max(0, b[i].min() - 8), b[i].max() + 9) for i in range(3))
    d = ndi.distance_transform_edt(~m[sl], sampling=(sx, sy, sz)) <= mm
    o = np.zeros(m.shape, bool); o[sl] = d; return o
bone_any = allv | (ct > 250) & dil(allv, 2.0)
# S1 upper part for the L5/S1 level
zs = np.where(sac.any((0, 1)))[0]; ztop = zs.max()
s1 = sac & (Z > ztop - int(34 / sz))
s1body = s1 & (VV >= 6.0) & (A < 26)
s1art = s1 & (VV < 2.0) & (A > 8) & (A < 30) & (Z > ztop - int(22 / sz))
LV = VN + ['S1']
for a, b in zip(LV[:-1], LV[1:]):
    rx = info[a][0]; ya = info[a][1]
    for s in ('right', 'left'):
        au = parts.get(f'articular_{a}_{s}'); al = side(s1art, s) if b == 'S1' else parts.get(f'articular_{b}_{s}')
        if au is not None and al is not None and au.any() and al.any():
            j = dil(au, 2.0) & dil(al, 2.0)
            if j.sum() * sx * sy * sz > 40: parts[f'facet_{a}_{b}_{s}'] = j
        pu = parts.get(f'pedicle_{a}_{s}')
        if pu is None: continue
        zhi_f = np.percentile(np.where(pu)[2], 12)
        if b == 'S1':
            zlo_f = zhi_f - 20 / sz
        else:
            pl = parts.get(f'pedicle_{b}_{s}'); zlo_f = np.percentile(np.where(pl)[2], 90)
        f = (Z >= zlo_f) & (Z <= zhi_f) & (A > rx + 0.5) & (A < rx + TW[a] - 1.0) & (VV > -2.0) & (VV < ya + 3.0) & (ct < 200) & ~bone_any & ~cord
        f = side(f, s); f = ndi.binary_opening(f, np.ones((2, 2, 2), bool))
        lab, k = ndi.label(f)
        if k:
            sizes = ndi.sum(f, lab, range(1, k + 1)); parts[f'foramen_{a}_{b}_{s}'] = lab == (int(np.argmax(sizes)) + 1)
    bu = parts[f'body_{a}']; bl = s1body if b == 'S1' else parts[f'body_{b}']
    zu = np.where(bu.any(2), bu.argmax(2), -1)
    zl = np.where(bl.any(2), NZ - 1 - bl[:, :, ::-1].argmax(2), -1)
    both = (zu >= 0) & (zl >= 0) & (zu > zl) & ((zu - zl) * sz < 22)
    d = both[:, :, None] & (Z > zl[:, :, None]) & (Z < zu[:, :, None]) & ~bone_any & (ct < 250)
    d = ndi.binary_opening(d, np.ones((3, 3, 1), bool))
    lab, k = ndi.label(d)
    if k: sizes = ndi.sum(d, lab, range(1, k + 1)); d = lab == (int(np.argmax(sizes)) + 1)
    parts[f'disc_{a}_{b}'] = d
canal = dil(cord, 2.6) & ~cord & (ct < 200) & ~bone_any
zc = np.where(cord.any((0, 1)))[0]
other = Parts()
for k in ['hip_right', 'hip_left', 'sacrum', 'rib_right_12', 'rib_left_12', 'rib_right_11', 'rib_left_11', 'aorta', 'inferior_vena_cava', 'iliac_artery_right', 'iliac_artery_left',
          'iliac_vena_right', 'iliac_vena_left', 'kidney_right', 'kidney_left', 'iliopsoas_right', 'iliopsoas_left', 'autochthon_right', 'autochthon_left',
          'gluteus_maximus_right', 'gluteus_maximus_left', 'gluteus_medius_right', 'gluteus_medius_left', 'gluteus_minimus_right', 'gluteus_minimus_left',
          'colon', 'small_bowel', 'liver', 'spleen', 'pancreas', 'duodenum', 'stomach', 'adrenal_gland_right', 'adrenal_gland_left', 'lung_lower_lobe_right', 'lung_lower_lobe_left']:
    other[k] = sac if k == 'sacrum' else ld(k)
old = json.load(open('/home/claude/rtanatomy/site/lspine_labels.json'))
k2id = {l['key']: l['id'] for l in old}; used = set(k2id.values()); free = [i for i in range(1, 256) if i not in used]
out = np.zeros(ct.shape, np.uint8)
def paint(k, m, over=True):
    if m is None or not m.any(): return
    if k not in k2id: k2id[k] = free.pop(0)
    if over: out[m] = k2id[k]
    else: out[m & (out == 0)] = k2id[k]
bone_keys = [k for k in other if k.split('_')[0] in ('hip', 'sacrum', 'rib')]
for k in other:
    if k not in bone_keys: paint(k, other[k], over=False)
for k in bone_keys: paint(k, other[k])
paint('spinal_cord', cord); paint('canal', canal)
ks = [k for k in parts]
for k in ks:
    if k.startswith(('disc_', 'foramen_')): paint(k, parts[k])
for k in ks:
    if not k.startswith(('disc_', 'foramen_', 'facet_')): paint(k, parts[k])
for k in ks:
    if k.startswith('facet_'): paint(k, parts[k])
nib.save(nib.Nifti1Image(out, ct_im.affine), f'{W}/seg/a7_labels.nii.gz')
json.dump(k2id, open(f'{W}/seg/k2id.json', 'w'))
cnt = np.bincount(out.ravel(), minlength=256); oldkeys = {l['key'] for l in old}
print('old keys now missing/empty:', sorted(k for k in oldkeys if cnt[k2id[k]] == 0))
print('new keys:', sorted(k for k in k2id if k not in oldkeys and cnt[k2id[k]] > 0))
vv = sx * sy * sz / 1000
for k in sorted(k2id, key=lambda k: k2id[k]): print(k2id[k], k, round(float(cnt[k2id[k]]) * vv, 1), end=' | ')
