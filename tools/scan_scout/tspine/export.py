"""Write the site files for tspine from the working grid (work.nii.gz + labels.nii.gz)."""
import json, gzip, base64, re, os, sys, numpy as np, nibabel as nib
from scipy import ndimage as ndi
W = '/root/w'; SITE = '/home/claude/rtanatomy/site'; OUT = W + '/out'; os.makedirs(OUT, exist_ok=True)
im = nib.load(f'{W}/nii/work.nii.gz'); pix = tuple(round(abs(float(v)), 4) for v in im.header.get_zooms()[:3])
ct = np.asarray(im.dataobj)[::-1, ::-1]; sg = np.asarray(nib.load(f'{W}/seg/labels.nii.gz').dataobj)[::-1, ::-1]   # viewer order: x = patient right +, y = anterior +, z = superior +
body = ct > -350; body = ndi.binary_opening(body, np.ones((3, 3, 1), bool)); lab, k = ndi.label(body); sizes = ndi.sum(body, lab, range(1, k + 1)); body = lab == (int(np.argmax(sizes)) + 1)
for z in range(body.shape[2]): body[:, :, z] = ndi.binary_fill_holes(body[:, :, z])
body = ndi.binary_dilation(body, iterations=2)
ct = np.where(body, ct, -1024); sg = np.where(body, sg, 0).astype(np.uint8)
lut = np.array(json.load(open(f'{SITE}/lspine_case.json'))['lut'])
edges = (lut[1:] + lut[:-1]) / 2; idx = np.searchsorted(edges, ct.ravel()).reshape(ct.shape).astype(np.uint8)
def nii_b64(a):
    n = nib.Nifti1Image(np.ascontiguousarray(a), np.diag([*pix, 1.0])); n.header.set_data_dtype(np.uint8); n.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(n.to_bytes(), 9)).decode()
c = nii_b64(idx); s = nii_b64(sg); print('ct b64 MB', len(c) / 1e6, 'seg', len(s) / 1e6, idx.shape, pix)
P = 14500000; names = []
for i in range(0, len(c), P):
    n = f'tspine_ct_part{i // P:02d}.txt'; open(f'{OUT}/{n}', 'w').write(c[i:i + P]); names.append(n)
open(f'{OUT}/tspine_seg.b64.txt', 'w').write(s)
k2id = json.load(open(f'{W}/seg/k2id.json'))
cnt = np.bincount(sg.ravel(), minlength=256)
SIDE = lambda s: s.capitalize()
FIX = {'aorta': ('Aorta (arch and descending)', 'Vessels', 'core'), 'esophagus': ('Oesophagus', 'Organs', 'core'), 'trachea': ('Trachea', 'Organs', 'core'), 'heart': ('Heart', 'Organs', 'sup'),
       'lung_right': ('Right lung', 'Organs', 'sup'), 'lung_left': ('Left lung', 'Organs', 'sup'), 'autochthon_right': ('Right deep back muscles (erector spinae and transversospinalis)', 'Muscles', 'core'),
       'autochthon_left': ('Left deep back muscles (erector spinae and transversospinalis)', 'Muscles', 'core'), 'canal': ('Spinal canal', 'Nervous system', 'core'),
       'spinal_cord': ('Spinal cord and thecal sac', 'Nervous system', 'core'), 'vertebrae_C7': ('C7 vertebra', 'Bones', 'core'), 'vertebrae_L1': ('L1 vertebra', 'Bones', 'core')}
PART = {'body': 'body', 'lamina': 'lamina', 'spinous': 'spinous process', 'pedicle': 'pedicle', 'transverse': 'transverse process', 'articular': 'articular process'}
ORD = ['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth']
def meta(k):
    if k in FIX: n, c, t = FIX[k]; return dict(key=k, name=n, cat=c, tier=t)
    p = k.split('_')
    if p[0] in PART:
        lv = p[1]; core = lv in ('T1', 'T4', 'T6', 'T8', 'T10', 'T12')
        nm = (f'{SIDE(p[2])} {lv} {PART[p[0]]}' if len(p) > 2 else f'{lv} {PART[p[0]]}')
        return dict(key=k, name=nm, cat='Bones', tier='core' if (core or p[0] == 'body') else 'sup')
    if p[0] in ('facet', 'foramen'):
        return dict(key=k, name=f"{SIDE(p[3])} {p[1]}/{p[2]} " + ('facet joint' if p[0] == 'facet' else 'neural foramen'), cat='Joints and foramina', tier='core' if p[1] in ('T4', 'T6', 'T8', 'T10') else 'sup')
    if p[0] == 'disc': return dict(key=k, name=f'{p[1]}/{p[2]} disc', cat='Discs', tier='core')
    if p[0] == 'costovertebral':
        i = int(p[1][1:]); return dict(key=k, name=f'{SIDE(p[2])} costovertebral joint (head of rib {i})', cat='Joints and foramina', tier='core' if i in (4, 6, 8) else 'sup')
    if p[0] == 'costotransverse':
        i = int(p[1][1:]); return dict(key=k, name=f'{SIDE(p[2])} costotransverse joint (rib {i})', cat='Joints and foramina', tier='core' if i in (4, 6, 8) else 'sup')
    if p[0] == 'rib':
        i = int(p[2]); return dict(key=k, name=f'{SIDE(p[1])} {ORD[i]} rib', cat='Bones', tier='core')
    raise KeyError(k)
L = []
for k, i in sorted(k2id.items(), key=lambda t: t[1]):
    if cnt[i] < 20: print('EMPTY or tiny, dropped:', k, cnt[i]); sg[sg == i] = 0; continue
    d = meta(k); d['id'] = i
    pts = np.array(np.where(sg == i)).T; cen = pts.mean(0); p = pts[np.argmin((((pts - cen) * np.array(pix)) ** 2).sum(1))]
    d['f'] = [round((p[j] + 0.5) / sg.shape[j], 4) for j in range(3)]; L.append(d)
s = nii_b64(sg); open(f'{OUT}/tspine_seg.b64.txt', 'w').write(s)
json.dump(L, open(f'{OUT}/tspine_labels.json', 'w'))
case = dict(ct=names, seg=['tspine_seg.b64.txt'], phases=None, labels='tspine_labels.json', lut=[int(v) for v in lut], dims=list(map(int, idx.shape)), fig=[int(v) for v in sys.argv[1:3]])
json.dump(case, open(f'{OUT}/tspine_case.json', 'w'))
print(len(L), 'labels', names, case['dims'])
