#!/usr/bin/env python3
"""Contact sheets for checking spaces and nodal regions by eye.
  python3 tools/spaces/render.py <case> <seg.npy or -> <out.png> <view> <slices,comma> [ids,comma|all|new] [x0:x1,y0:y1 crop in array coords]
Array axes [z, y, x]; pictures are drawn as the viewer draws them (patient's right on screen left)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'test_builder'))
import vol
PAL = [(163,230,53),(45,212,191),(250,204,21),(248,113,113),(96,165,250),(232,121,249),(251,146,60),(255,255,255),(52,211,153),(244,114,182),(129,140,248),(253,224,71)]
def sheet(cid, seg, out, view, slices, ids='new', crop=None, cols=4, scale=2, fill=True):
    C = vol.case(cid); HU = C['lut'][C['ct']].astype(np.float32)
    old = set(l['id'] for l in C['labels'])
    if ids == 'new': ids = sorted(set(np.unique(seg)) - old - {0})
    elif ids == 'all': ids = sorted(set(np.unique(seg)) - {0})
    tiles = []
    for s in slices:
        g = HU[s] if view == 'ax' else HU[:, s, :] if view == 'cor' else HU[:, :, s]
        m = seg[s] if view == 'ax' else seg[:, s, :] if view == 'cor' else seg[:, :, s]
        if crop: g = g[crop[0]:crop[1], crop[2]:crop[3]]; m = m[crop[0]:crop[1], crop[2]:crop[3]]
        g = g[::-1, ::-1]; m = m[::-1, ::-1]
        im = np.clip((g + 160) / 400 * 255, 0, 255).astype(np.uint8); rgb = np.stack([im] * 3, -1).astype(np.float32)
        for n, i in enumerate(ids):
            k = m == i
            if not k.any(): continue
            c = np.array(PAL[n % len(PAL)], np.float32)
            if fill: rgb[k] = rgb[k] * 0.55 + c * 0.45
            e = k & ~(np.roll(k, 1, 0) & np.roll(k, -1, 0) & np.roll(k, 1, 1) & np.roll(k, -1, 1)); rgb[e] = c
        t = Image.fromarray(rgb.astype(np.uint8)).resize((rgb.shape[1] * scale, rgb.shape[0] * scale), Image.LANCZOS)
        ImageDraw.Draw(t).text((4, 2), '%s %d' % (view, s), fill=(255, 255, 0)); tiles.append(t)
    w, h = tiles[0].size; rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * rows))
    for n, t in enumerate(tiles): S.paste(t, ((n % cols) * w, (n // cols) * h))
    S.save(out); return ids
if __name__ == '__main__':
    cid, sp, out, view, sl = sys.argv[1:6]
    seg = vol.case(cid)['sg'] if sp == '-' else np.load(sp)
    ids = sys.argv[6] if len(sys.argv) > 6 else 'new'
    if ids not in ('new', 'all'): ids = [int(v) for v in ids.split(',')]
    crop = None
    if len(sys.argv) > 7: a, b = sys.argv[7].split(','); crop = [int(v) for v in a.split(':')] + [int(v) for v in b.split(':')]
    print(sheet(cid, seg, out, view, [int(v) for v in sl.split(',')], ids, crop))
