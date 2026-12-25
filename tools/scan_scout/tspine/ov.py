"""Overlay pictures on the working grid: python3 ov.py out.png ax|cor|sag index [key ...]  (keys from k2id; none = all labels)"""
import sys, json, numpy as np, nibabel as nib
from PIL import Image
W = '/root/w'
ct = np.asarray(nib.load(f'{W}/nii/work.nii.gz').dataobj); sg = np.asarray(nib.load(f'{W}/seg/labels.nii.gz').dataobj)
k2id = json.load(open(f'{W}/seg/k2id.json'))
out, view, i = sys.argv[1], sys.argv[2], int(sys.argv[3]); keys = sys.argv[4:]
zoom = None
if keys and keys[0].startswith('zoom='): zoom = [int(v) for v in keys[0][5:].split(',')]; keys = keys[1:]   # r0,r1,c0,c1 on the picture
import fnmatch
if keys: keys = [k for pat in keys for k in k2id if fnmatch.fnmatch(k, pat)]
cut = {'ax': lambda a: a[:, :, i].T, 'cor': lambda a: a[:, i, :].T[::-1], 'sag': lambda a: a[i, :, :].T[::-1]}[view]
c = cut(ct).astype(float); s = cut(sg)
g = np.clip((c - (400 - 900)) / 1800 * 255, 0, 255)
rgb = np.stack([g] * 3, -1)
rng = np.random.RandomState(3); pal = rng.randint(60, 255, (256, 3)); pal[0] = 0
ids = [k2id[k] for k in keys] if keys else list(range(1, 256))
m = np.isin(s, ids)
edge = m & ~(np.roll(s, 1, 0) == s) | m & ~(np.roll(s, 1, 1) == s)
rgb[m] = rgb[m] * 0.6 + pal[s[m]] * 0.4; rgb[edge] = pal[s[edge]]
# axial: column index = patient left +, so patient right is already on screen left
f = 3
if zoom: rgb = rgb[zoom[0]:zoom[1], zoom[2]:zoom[3]]; f = 6
Image.fromarray(rgb.astype(np.uint8)).resize((rgb.shape[1] * f, rgb.shape[0] * f), Image.NEAREST).save(out)
