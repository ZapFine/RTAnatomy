"""Load a scan and its outlines the way the site does, and cut slices in screen orientation.
Used by the Test builder agent to choose and check test questions (python3 tools/test_builder/render.py)."""
import json, os, gzip, base64, struct
import numpy as np
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site')
def nifti(files):
    raw = gzip.decompress(base64.b64decode(''.join(open(os.path.join(SITE, f)).read() for f in files)))
    dim = struct.unpack_from('<3h', raw, 42); typ = struct.unpack_from('<h', raw, 70)[0]
    pix = struct.unpack_from('<3f', raw, 80); off = int(round(struct.unpack_from('<f', raw, 108)[0])); n = dim[0] * dim[1] * dim[2]
    a = np.frombuffer(raw, dtype='<i2' if typ == 4 else np.uint8, count=n, offset=off)
    return a.reshape(dim[2], dim[1], dim[0]), pix          # [z, y, x]
_cache = {}
def case(cid, phase=0):
    k = (cid, phase)
    if k in _cache: return _cache[k]
    info = json.load(open(os.path.join(SITE, cid + '_case.json')))
    ph = info['phases'][phase] if info.get('phases') else info
    ct, pix = nifti(ph['ct']); sg, _ = nifti(ph['seg'])
    labels = json.load(open(os.path.join(SITE, info['labels'])))
    lut = np.array(info['lut'], dtype=np.int16) if info.get('lut') else None
    pet = nifti(info['pet'])[0] if info.get('pet') else None
    _cache[k] = dict(info=info, pet=pet, ct=ct, sg=sg, pix=pix, labels=labels, lut=lut, byKey={o['key']: o for o in labels}, byId={o['id']: o for o in labels})
    return _cache[k]
def cut(vol, view, s):
    """2D array [row, col] exactly as viewer.html draws it (radiological: patient's right on screen left)."""
    if view == 'ax': return vol[s][::-1, ::-1]
    if view == 'cor': return vol[:, s, :][::-1, ::-1]
    return vol[:, :, s][::-1, ::-1]
def aspect(pix, view):
    """(sx, sy) pixel size for the plane."""
    return (pix[0], pix[1]) if view == 'ax' else (pix[0], pix[2]) if view == 'cor' else (pix[1], pix[2])
WIN = {'soft': (-160, 240), 'bone': (-450, 1050), 'lung': (-1350, 150)}
MRW = {'soft': (0, 255), 'bone': (25, 190), 'lung': (0, 150)}
def grey(C, view, s, win='soft'):
    a = cut(C['ct'], view, s).astype(np.float32)
    if C['lut'] is not None: a = C['lut'][cut(C['ct'], view, s)].astype(np.float32); lo, hi = WIN[win]
    else: lo, hi = MRW[win] if C['info'].get('mr') else WIN[win]
    return np.clip((a - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8)
def rgb(C, view, s, win='soft', pm='ct'):
    """the picture as test.html draws it: CT, PET alone (black on white) or fused (hot colours over the CT)"""
    g = grey(C, view, s, win).astype(np.float32); out = np.stack([g, g, g], -1)
    if C.get('pet') is None or pm == 'ct': return out.astype(np.uint8)
    p = cut(C['pet'], view, s).astype(np.float32)
    if pm == 'pet': v = 255 - np.minimum(255, p * 2.1); return np.stack([v, v, v], -1).astype(np.uint8)
    t = np.minimum(255, np.floor(p * 1.3)) / 255; hot = np.stack([np.minimum(1, 3 * t), np.clip(3 * t - 1, 0, 1), np.clip(3 * t - 2, 0, 1)], -1) * 255
    a = np.where(p > 30, np.minimum(0.85, (p - 30) / 70), 0)[..., None]
    return (out + (hot - out) * a).astype(np.uint8)
