"""New `headneck` (CPTAC-CM C3L-06113): merge TotalSegmentator tasks, tidy, write the site files. Paths are scratch paths (/root/wi)."""
import json, gzip, base64, os, sys, numpy as np, nibabel as nib
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
SITE = '/home/claude/rt-images/site'; ID = 'headneck'; os.chdir('/root/wi')
im = nib.load('nii/hn68.nii.gz'); ct = np.asarray(im.dataobj); MM = float(im.header.get_zooms()[0]); SZ = float(im.header.get_zooms()[2])
base = json.load(open('labels_old.json')); META = {l['key']: l for l in base if l['id'] < 96 and l['key'] != 'cyst_hn'}
META['optic_nerve_right']['name'] = 'Right optic nerve'; META['optic_nerve_left']['name'] = 'Left optic nerve'
for i, (k, n) in enumerate([('eye_right', 'Right eye (globe)'), ('eye_left', 'Left eye (globe)'), ('lens_right', 'Right lens'), ('lens_left', 'Left lens')]): META[k] = dict(id=108 + i, key=k, name=n, cat='Organs', tier='sup')
out = np.zeros(ct.shape, np.uint8)
def load(t): s = np.asarray(nib.load(f'seg/{t}.nii.gz').dataobj).astype(np.uint8); return s, {v: k for k, v in class_map[t.split('__')[0]].items()}
def lcc(m, keep=1, frac=0.15):
    lab, k = ndi.label(m)
    if k <= 1: return m
    sz = np.bincount(lab.ravel()); sz[0] = 0; o = np.argsort(-sz)[:keep]; return np.isin(lab, [i for i in o if sz[i] >= frac * sz.max()])
def smooth(m, s=0.7):
    """round off voxel steps"""
    w = np.where(m)
    if not len(w[0]): return m
    sl = tuple(slice(max(0, a.min() - 4), a.max() + 5) for a in w); r = np.zeros_like(m); r[sl] = ndi.gaussian_filter(m[sl].astype(np.float32), s) > 0.5; return r
done = set()
def put(m, key, sm=0):
    if sm: m = smooth(m, sm)
    if not m.any(): print('EMPTY', key); return
    out[m] = META[key]['id']; done.add(key)
T, ti = load('total'); B, bi = load('headneck_bones_vessels'); G, gi = load('head_glands_cavities'); H, hi = load('head_muscles')
Ma, mi = np.asarray(nib.load('seg/headneck_muscles_a.nii.gz').dataobj).astype(np.uint8), {v: k for k, v in class_map['headneck_muscles'].items()}
Mb = np.asarray(nib.load('seg/headneck_muscles_b.nii.gz').dataobj).astype(np.uint8); ZJ = 152; M = Ma.copy(); M[:, :, :ZJ] = Mb[:, :, :ZJ]; del Ma, Mb   # two blocks, joined at slice 152
S2 = ('right', 'left')
# ---- bones
skull = T == ti['skull']; put(T == ti['brain'], 'brain', 1)
bone = ct > 180; sk = ndi.binary_closing(skull & bone, iterations=1) | (skull & bone); put(sk, 'skull_hn')
# the jaw touches the skull at the joints: split by watershed, so the cut falls at the thinnest dark line between two seeds
from skimage.segmentation import watershed
X, Y, Z = np.ogrid[:ct.shape[0], :ct.shape[1], :ct.shape[2]]; sb = skull & (ct > 250); mk = np.zeros(ct.shape, np.int8)
mk[sb & (Z < 228) & (Y < 150)] = 1                                             # body, angles and lower rami
mk[sb & ((Z > 288) | (Y > 202) | ((Z > 246) & (abs(X - 184) < 42)))] = 2       # cranium, zygomatic arches, maxilla and pterygoid plates
ws = watershed(-ndi.gaussian_filter(np.clip(ct, 0, 1800).astype(np.float32), 0.6), mk, mask=ndi.binary_dilation(skull & (ct > 180))); mand = (ws == 1) & skull
zz = np.where(mand.any((0, 1)))[0]; print('mandible z', zz[0], zz[-1], int(mand.sum())); put(lcc(mand), 'mandible', 0.6)
for v in ['C1', 'C2']: put(lcc(T == ti['vertebrae_' + v]), 'vertebrae_' + v, 0.6)
for v in ['C3', 'C4', 'C5', 'C6', 'C7']: put(lcc(T == ti['vertebrae_' + v]), 'cvertebra_' + v, 0.6)
for v in ['T1', 'T2', 'T3', 'T4']:
    if (T == ti['vertebrae_' + v]).any(): put(lcc(T == ti['vertebrae_' + v]), 'tvertebra_' + v, 0.6)
for k in ['clavicula_right', 'clavicula_left', 'rib_right_1', 'rib_left_1', 'rib_right_2', 'rib_left_2', 'scapula_right', 'scapula_left', 'sternum']: put(lcc(T == ti[k]), k, 0.6)
put(T == ti['spinal_cord'], 'spinal_cord', 0.8)
for s in S2: put(np.isin(T, [ti[f'lung_upper_lobe_{s}'], ti[f'lung_lower_lobe_{s}']] + ([ti['lung_middle_lobe_right']] if s == 'right' else [])), 'lung_apex_' + s)
# ---- muscles
for s in S2: put(T == ti['autochthon_' + s], 'autochthon_' + s, 0.8)
for k in ['trapezius', 'levator_scapulae', 'sternocleidomastoid', 'anterior_scalene', 'middle_scalene', 'posterior_scalene', 'prevertebral', 'platysma']:
    for s in S2: put(lcc(M == mi[f'{k}_{s}'], 2), f'{k}_{s}', 0.6 if k != 'platysma' else 0)
for a, k in [('sterno_thyroid', 'sternothyroid'), ('thyrohyoid', 'thyrohyoid')]:
    for s in S2: put(lcc(M == mi[f'{a}_{s}']), f'{k}_{s}')
put(np.isin(M, [mi[x + '_pharyngeal_constrictor'] for x in ('superior', 'middle', 'inferior')]), 'pharyngeal_constrictors')
for k in ['temporalis', 'masseter', 'lateral_pterygoid', 'medial_pterygoid', 'digastric']:
    for s in S2: put(lcc(H == hi[f'{k}_{s}']), f'{k}_{s}', 0.6)
put(lcc(H == hi['tongue']), 'tongue', 0.8)
# ---- organs and airway
for k in ['trachea', 'esophagus', 'thyroid_gland']: put(lcc(T == ti[k], 2), k, 0.7)
for k in ['soft_palate', 'nasopharynx', 'oropharynx', 'hypopharynx', 'nasal_cavity_right', 'nasal_cavity_left', 'auditory_canal_right', 'auditory_canal_left', 'parotid_gland_right', 'parotid_gland_left', 'submandibular_gland_right', 'submandibular_gland_left']: put(lcc(G == gi[k], 2), k, 0.6)
for s in S2: put(lcc(G == gi['optic_nerve_' + s]), 'optic_nerve_' + s); put(lcc(G == gi['eye_' + s]), 'eye_' + s, 0.6); put(lcc(G == gi['eye_lens_' + s]), 'lens_' + s)
for k in ['larynx_air', 'thyroid_cartilage', 'cricoid_cartilage', 'hyoid']: put(lcc(B == bi[k], 3, 0.03), k)
# ---- vessels
for k in ['brachiocephalic_trunk', 'subclavian_artery_right', 'subclavian_artery_left', 'brachiocephalic_vein_right', 'brachiocephalic_vein_left', 'common_carotid_artery_right', 'common_carotid_artery_left']: put(lcc(T == ti[k]), k, 0.6)
for s in S2:
    put(lcc(B == bi[f'styloid_process_{s}'], 2), f'styloid_{s}'); put(lcc(B == bi[f'internal_carotid_artery_{s}'], 2), f'internal_carotid_artery_{s}'); put(lcc(B == bi[f'internal_jugular_vein_{s}'], 2), f'internal_jugular_vein_{s}')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixes.py')).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixes.py')) else None
# ---- tidy: no outline outside the body or in the blanked face; specks out
AIR = [META[k]['id'] for k in ('larynx_air', 'nasopharynx', 'oropharynx', 'hypopharynx', 'nasal_cavity_right', 'nasal_cavity_left', 'auditory_canal_right', 'auditory_canal_left', 'trachea', 'lung_apex_right', 'lung_apex_left')]
out[(ct <= -1020) & ~np.isin(out, AIR)] = 0
for key in list(done):
    i = META[key]['id']; m = out == i
    if not m.any(): print('GONE', key); continue
    lab, k = ndi.label(m)
    if k > 1: sz = np.bincount(lab.ravel()); sz[0] = 0; bad = sz < max(8, 0.03 * sz.max()); bad[0] = False; out[bad[lab]] = 0
print('missing', set(META) - done)
nib.save(nib.Nifti1Image(out, im.affine), 'seg/hn_final.nii.gz')
if '--write' in sys.argv:
    ctv = ct[::-1, ::-1]; sg = out[::-1, ::-1]; old = json.load(open(f'{SITE}/{ID}_case.json')); lut = np.array(json.load(open(f'{SITE}/gyn_case.json'))['lut']); e = (lut[1:] + lut[:-1]) / 2
    idx = np.empty(ctv.shape, np.uint8)
    for x in range(ctv.shape[0]): idx[x] = np.searchsorted(e, ctv[x].ravel()).reshape(ctv.shape[1:])
    pix = (round(MM, 4), round(MM, 4), round(SZ, 4))
    def b64(a):
        n = nib.Nifti1Image(np.ascontiguousarray(a), np.diag([*pix, 1.0])); n.header.set_data_dtype(np.uint8); n.header.set_zooms(pix); return base64.b64encode(gzip.compress(n.to_bytes(), 9, mtime=0)).decode()
    c = b64(idx); g = b64(sg); P = 14500000; names = []
    for i in range(0, len(c), P): n = f'{ID}_ct_part{i // P:02d}.txt'; open(f'{SITE}/{n}', 'w').write(c[i:i + P]); names.append(n)
    open(f'{SITE}/{ID}_seg.b64.txt', 'w').write(g); print('MB', len(c) / 1e6, len(g) / 1e6, idx.shape)
    L = []; pos = ndi.find_objects(sg)
    for key, d in sorted(META.items(), key=lambda t: t[1]['id']):
        i = d['id']; sl = pos[i - 1] if i <= len(pos) else None
        if key not in done or sl is None: continue
        pts = np.argwhere(sg[sl] == i) + [s.start for s in sl]; cen = pts.mean(0); p = pts[np.argmin(((pts - cen) ** 2).sum(1))]
        L.append(dict(id=i, key=key, name=d['name'], cat=d['cat'], f=[round((int(p[j]) + 0.5) / sg.shape[j], 4) for j in range(3)], tier=d['tier']))
    json.dump(L, open(f'{SITE}/{ID}_labels.json', 'w'), ensure_ascii=False)
    old.update(ct=names, seg=[f'{ID}_seg.b64.txt'], dims=list(map(int, idx.shape)), mm=round(MM, 2), fig=[2, 34], lut=lut.tolist()); json.dump(old, open(f'{SITE}/{ID}_case.json', 'w')); print(len(L), 'labels', names)
