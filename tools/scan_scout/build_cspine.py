"""Split TotalSegmentator vertebrae into parts by geometry and assemble the cspine label map.
Works on the m7_crop grid (array axes: x = patient left +, y = posterior +, z = superior +)."""
import sys, os, json, numpy as np, nibabel as nib
from scipy import ndimage as ndi
W = '/home/claude/work'
ct_im = nib.load(f'{W}/nii/m7_crop.nii.gz'); ct = np.asarray(ct_im.dataobj).astype(np.int16)
sx, sy, sz = [abs(float(v)) for v in ct_im.header.get_zooms()[:3]]
NX, NY, NZ = ct.shape
def ld(task, name):
    p = f'{W}/seg/{task}/{name}.nii.gz'
    if not os.path.exists(p): print('missing', task, name); return np.zeros(ct.shape, bool)
    m = np.asarray(nib.load(p).dataobj) > 0
    if m.shape != ct.shape:
        x0, x1, y0, y1, z0 = json.load(open(f'{W}/seg/hncrop.json')); o = np.zeros(ct.shape, bool); o[x0:x1, y0:y1, z0:] = m; m = o
    return m
VN = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'T1', 'T2']
V = {n: ld('total', 'vertebrae_' + n) for n in VN}
allv = np.zeros(ct.shape, bool)
for n in VN + ['T3', 'T4']: allv |= (V[n] if n in V else ld('total', 'vertebrae_' + n))
cord = ld('total', 'spinal_cord')
# cord centre line per axial slice (smoothed, extrapolated)
zz = np.arange(NZ); cx = np.full(NZ, np.nan); cy = np.full(NZ, np.nan)
for z in range(NZ):
    m = cord[:, :, z]
    if m.sum() > 20: xs, ys = np.where(m); cx[z] = xs.mean(); cy[z] = ys.mean()
ok = ~np.isnan(cx); cx = np.interp(zz, zz[ok], cx[ok]); cy = np.interp(zz, zz[ok], cy[ok])
cx = ndi.uniform_filter1d(cx, 15, mode='nearest'); cy = ndi.uniform_filter1d(cy, 15, mode='nearest')
X, Y, Z = np.meshgrid(np.arange(NX), np.arange(NY), np.arange(NZ), indexing='ij', sparse=True)
U = (X - cx[None, None, :]) * sx          # mm, + = patient left
VV = -(Y - cy[None, None, :]) * sy        # mm, + = anterior
U = np.ascontiguousarray(np.broadcast_to(U, ct.shape), dtype=np.float32); VV = np.ascontiguousarray(np.broadcast_to(VV, ct.shape), dtype=np.float32)
A = np.abs(U)
out = np.zeros(ct.shape, np.uint8)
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
    """canal half width (rx), distance to body back wall (ya), distance to lamina (yp) for one vertebra"""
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
    return f(rxs, 11.0), f(yas, 7.0), f(yps, 8.0)
def side(m, s): return m & ((U > 0) if s == 'left' else (U <= 0))
info = {}
for n in VN:
    m = V[n]
    if not m.any(): print('no vertebra', n); continue
    rx, ya, yp = ring(m); info[n] = (rx, ya, yp); print(n, 'rx %.1f ya %.1f yp %.1f vox %d' % (rx, ya, yp, m.sum()))
    spin = m & (VV < -(yp + 2.5)) & (A < 4.5 + 0.9 * (-VV - yp - 2.5))
    if n == 'C1':
        # transverse foramen: low density holes inside the lateral part of the ring
        aT = 26.0
        ant = m & (A < 9.0) & (VV > 4.0)
        post = m & (VV < -5.0) & (A < aT) & ~ant
        # the posterior arch starts behind the lateral mass
        lat = m & ~ant & ~post & (A < aT)
        trn = m & (A >= aT)
        parts['anteriorarch_C1'] = ant; parts['posteriorarch_C1'] = post
        for s in ('right', 'left'):
            parts[f'lateralmass_C1_{s}'] = side(lat, s); parts[f'transverse_C1_{s}'] = side(trn, s)
        continue
    # body half width: lateral extent of the vertebra through the middle of the body
    ws = []
    for z in np.where(m.any((0, 1)))[0]:
        band = m[:, :, z] & (VV[:, :, z] > ya + 3) & (VV[:, :, z] < ya + 7)
        if band.sum() > 30: ws.append(np.percentile(A[:, :, z][band], 97))
    wb = float(np.percentile(ws, 35)) if ws else rx
    thor = n.startswith('T')
    if not thor: wb = min(wb, rx + 1.5)
    info[n] += (wb,)
    bodyz = m & (VV >= ya - 0.7) & (A <= wb)
    lat = m & ~bodyz & ~spin
    lam = lat & (VV < 0.0) & (A < rx + 1.0)
    rest = lat & ~lam
    if thor:
        ped = rest & (VV >= 0.25 * ya) & (A < rx + 7)
        trn = rest & ~ped & (A >= rx + 9) & (VV < ya)
        art = rest & ~ped & ~trn & (VV < ya)
        bodyz |= rest & ~ped & ~trn & ~art
    else:
        ped = rest & (VV >= 0.25 * ya) & (VV < ya + 1.0) & (A < rx + 4.0)
        art = rest & ~ped & (VV < 0.25 * ya)
        trn = rest & ~ped & ~art
    if n == 'C2':
        # dens: the peg above the level of the C1 lateral masses' lower surface
        c1 = V['C1'] & (A > 8) & (A < 24) & (np.abs(VV) < 12)
        zd = np.where(c1.any((0, 1)))[0].min() if c1.any() else np.where(m.any((0, 1)))[0].max() - int(15 / sz)
        up = Z >= zd
        dens = bodyz & up & (A < 8.5)
        parts['dens_C2'] = dens
        # upper lateral parts of C2 carry the superior articular surfaces
        zb = np.where((bodyz & ~dens).any((0, 1)))[0]; zmid = zb.mean()
        sup = (m & ~dens & ~spin & ~lam) & (Z > zmid) & (A > 9.0) & (A < rx + 12) & (VV >= 0.25 * ya)
        art = (art | sup); ped = ped & ~sup; trn = trn & ~sup; bodyz = bodyz & ~dens & ~sup
    parts[f'body_{n}'] = bodyz; parts[f'lamina_{n}'] = lam; parts[f'spinous_{n}'] = spin
    for s in ('right', 'left'):
        parts[f'pedicle_{n}_{s}'] = side(ped, s); parts[f'transverse_{n}_{s}'] = side(trn, s); parts[f'articular_{n}_{s}'] = side(art, s)
def dil(m, mm):
    if not m.any(): return m
    b = np.where(m); sl = tuple(slice(max(0, b[i].min() - 8), b[i].max() + 9) for i in range(3))
    d = ndi.distance_transform_edt(~m[sl], sampling=(sx, sy, sz)) <= mm
    o = np.zeros(m.shape, bool); o[sl] = d; return o
nearcord = dil(cord, 3.5)
# ---- transverse foramina: low-density holes enclosed by the transverse process in the axial plane
st = np.ones((3, 3), bool)
for n in ['C1', 'C3', 'C4', 'C5', 'C6']:
    m = V[n]
    if not m.any(): continue
    rx = info[n][0]
    hole = np.zeros(ct.shape, bool)
    near = dil(m, 2.5)
    for z in np.where(m.any((0, 1)))[0]:
        bn = (ct[:, :, z] > 200) & near[:, :, z]
        f = ndi.binary_fill_holes(ndi.binary_closing(bn, st, iterations=2)); hole[:, :, z] = f & (ct[:, :, z] < 160)
    lo, hi = (rx + 6, rx + 22) if n == 'C1' else (rx + 0.5, rx + 10)
    hole &= (A > lo) & (A < hi) & (VV > (-9 if n == 'C1' else 0.5)) & (VV < 16) & ~nearcord
    hole = ndi.binary_opening(hole, np.ones((2, 2, 1), bool))
    for s in ('right', 'left'):
        h = side(hole, s); lab, k = ndi.label(h)
        if not k: continue
        sizes = ndi.sum(h, lab, range(1, k + 1)); b = int(np.argmax(sizes)) + 1
        if sizes[b - 1] * sx * sy * sz > 70: parts[f'tforamen_{n}_{s}'] = lab == b
# ---- facet joints, neural foramina, discs
bone_any = allv.copy()
for a, b in zip(VN[1:-1], VN[2:]):
    if a not in info or b not in info: continue
    rx = (info[a][0] + info[b][0]) / 2; ya = (info[a][1] + info[b][1]) / 2
    for s in ('right', 'left'):
        au, al = parts.get(f'articular_{a}_{s}'), parts.get(f'articular_{b}_{s}')
        if au is not None and al is not None and au.any() and al.any():
            j = dil(au, 1.6) & dil(al, 1.6)
            if j.sum() * sx * sy * sz > 25: parts[f'facet_{a}_{b}_{s}'] = j
        pu, pl = parts.get(f'pedicle_{a}_{s}'), parts.get(f'pedicle_{b}_{s}')
        if pu is not None and pl is not None and pu.any() and pl.any():
            zhi = np.percentile(np.where(pu)[2], 25); zlo = np.percentile(np.where(pl)[2], 75)
            f = (Z >= zlo) & (Z <= zhi) & (A > rx - 0.5) & (A < rx + 7.5) & (VV > 0.1 * ya) & (VV < ya + 2.5) & (ct < 220) & ~bone_any & ~cord
            f = side(f, s); f = ndi.binary_opening(f, np.ones((2, 2, 2), bool))
            lab, k = ndi.label(f)
            if k:
                sizes = ndi.sum(f, lab, range(1, k + 1)); parts[f'foramen_{a}_{b}_{s}'] = lab == (int(np.argmax(sizes)) + 1)
    bu, bl = parts[f'body_{a}'], parts[f'body_{b}']
    # column fill between the lower surface of the upper body and the upper surface of the lower body
    zu = np.where(bu.any(2), bu.argmax(2), -1)                       # lowest z of upper body per column
    zl = np.where(bl.any(2), NZ - 1 - bl[:, :, ::-1].argmax(2), -1)  # highest z of lower body per column
    both = (zu >= 0) & (zl >= 0) & (zu > zl) & ((zu - zl) * sz < 12)
    d = both[:, :, None] & (Z > zl[:, :, None]) & (Z < zu[:, :, None]) & ~bone_any
    d = ndi.binary_opening(d, np.ones((3, 3, 1), bool))
    if a != 'T1': parts[f'disc_{b}_{a}' if False else f'disc_{a}_{b}'] = d
# ---- canal ring around the cord
canal = dil(cord, 2.6) & ~cord & (ct < 220) & ~bone_any
zv = np.where(allv.any((0, 1)))[0]
parts['canal'] = canal
parts['spinal_cord'] = cord
np.save(f'{W}/seg/info.npy', info, allow_pickle=True)
# ---- other structures
other = Parts()
T = lambda n: ld('total', n)
for k in ['skull', 'clavicula_right', 'clavicula_left', 'rib_right_1', 'rib_left_1', 'rib_right_2', 'rib_left_2', 'scapula_right', 'scapula_left', 'trachea', 'esophagus', 'thyroid_gland',
          'common_carotid_artery_right', 'common_carotid_artery_left', 'subclavian_artery_right', 'subclavian_artery_left', 'autochthon_right', 'autochthon_left']:
    other[k] = T(k) & (VV < 20) if k == 'skull' else T(k)
for s in ('right', 'left'):
    lung = T(f'lung_upper_lobe_{s}') | T(f'lung_lower_lobe_{s}')
    if s == 'right': lung |= T('lung_middle_lobe_right')
    other[f'lung_apex_{s}'] = lung
B = lambda n: ld('headneck_bones_vessels', n); M = lambda n: ld('headneck_muscles', n)
for k in ['hyoid', 'thyroid_cartilage', 'cricoid_cartilage', 'larynx_air', 'internal_carotid_artery_right', 'internal_carotid_artery_left', 'internal_jugular_vein_right', 'internal_jugular_vein_left']:
    other[k] = B(k)
for s in ('right', 'left'):
    other[f'styloid_{s}'] = B(f'styloid_process_{s}')
    for k in ['sternocleidomastoid', 'anterior_scalene', 'middle_scalene', 'posterior_scalene', 'levator_scapulae', 'trapezius', 'platysma', 'thyrohyoid', 'prevertebral']:
        other[f'{k}_{s}'] = M(f'{k}_{s}')
    other[f'sternothyroid_{s}'] = M(f'sterno_thyroid_{s}')
other['pharyngeal_constrictors'] = M('superior_pharyngeal_constrictor') | M('middle_pharyngeal_constrictor') | M('inferior_pharyngeal_constrictor')
# ---- assemble, keeping the old ids for the old keys
old = json.load(open('/home/claude/rtanatomy/site/cspine_labels.json'))
k2id = {l['key']: l['id'] for l in old}; used = set(k2id.values()); free = [i for i in range(1, 256) if i not in used]
order_low = [k for k in other]                         # painted first
order_high = [k for k in parts if k not in ('canal', 'spinal_cord')]
final = {}
def paint(k, m, over=True):
    if m is None or not m.any(): return
    if k not in k2id: k2id[k] = free.pop(0)
    if over: out[m] = k2id[k]
    else: out[m & (out == 0)] = k2id[k]
    final[k] = 1
bone_keys = [k for k in other if k.split('_')[0] in ('skull', 'clavicula', 'rib', 'scapula', 'hyoid', 'styloid')]
for k in other:
    if k not in bone_keys: paint(k, other[k], over=False)
for k in bone_keys: paint(k, other[k])
paint('spinal_cord', parts['spinal_cord']); paint('canal', parts['canal'])
for k in order_high:
    if k.startswith(('disc_', 'foramen_')): paint(k, parts[k])
for k in order_high:
    if not k.startswith(('disc_', 'foramen_', 'facet_', 'tforamen_')): paint(k, parts[k])
for k in order_high:
    if k.startswith(('facet_', 'tforamen_')): paint(k, parts[k])
nib.save(nib.Nifti1Image(out, ct_im.affine), f'{W}/seg/m7_labels.nii.gz')
json.dump(k2id, open(f'{W}/seg/k2id.json', 'w'))
cnt = np.bincount(out.ravel(), minlength=256)
oldkeys = {l['key'] for l in old}
print('old keys now missing/empty:', sorted(k for k in oldkeys if cnt[k2id[k]] == 0))
print('new keys:', sorted(k for k in k2id if k not in oldkeys and cnt[k2id[k]] > 0))
need = json.load(open(f'{W}/lesson_keys.json')); print('lesson keys empty:', [k for k in need if cnt[k2id[k]] == 0])
for k in sorted(k2id, key=lambda k: k2id[k]): print(k2id[k], k, int(cnt[k2id[k]]), end=' | ')
