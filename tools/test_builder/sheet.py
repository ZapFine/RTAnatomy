#!/usr/bin/env python3
"""Draws every scan question of a test as the test page shows it (same crop, window, arrow or outline), six to a sheet,
so each can be checked by eye. On tap questions the target is outlined in blue (the test itself shows no outline).
  python3 tools/test_builder/sheet.py gynae OUTDIR"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol
tid, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
qs = [q for q in json.load(open(os.path.join(vol.SITE, 'tests.json')))[tid]['questions'] if q.get('case')]
if len(sys.argv) > 3: qs = [q for q in qs if q['id'] in sys.argv[3:]]
S = int(os.environ.get('SHEET_SIZE', 380))
def tile(q):
    C = vol.case(q['case'], q.get('phase', 0)); g = vol.rgb(C, q['view'], q['at']['s'], q.get('win', 'soft'), (q.get('pet') or 'fused') if C.get('pet') is not None else 'ct'); H, W = g.shape[:2]
    sx, sy = vol.aspect(C['pix'], q['view']); asp = sy / sx; bx = q['at'].get('box') or [0, 0, 1, 1]
    x0, y0, x1, y1 = int(bx[0] * W), int(bx[1] * H), int(math.ceil(bx[2] * W)), int(math.ceil(bx[3] * H))
    k = min(S / (x1 - x0), S / ((y1 - y0) * asp)); w, h = int((x1 - x0) * k), int((y1 - y0) * asp * k)
    im = Image.fromarray(g[y0:y1, x0:x1]).resize((w, h), Image.BILINEAR).convert('RGB'); d = ImageDraw.Draw(im)
    lab = vol.cut(C['sg'], q['view'], q['at']['s']); m = np.isin(lab, [C['byKey'][x]['id'] for x in [q['key']] + q.get('also', [])])[y0:y1, x0:x1]
    if q.get('mark') in ('outline', 'none'):
        mm = np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.NEAREST)) > 0; e = mm & ~ndi.binary_erosion(mm, iterations=1)
        a = np.array(im); a[e] = (255, 183, 3) if q['mark'] == 'outline' else (80, 170, 255); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if q.get('mark') == 'arrow':
        x, y = (q['at']['p'][0] * W - x0) * k, (q['at']['p'][1] * H - y0) * asp * k
        ang = math.radians(q['at']['ang']) if 'ang' in q['at'] else (math.atan2(y - h / 2, x - w / 2) or -0.8); ux, uy = math.cos(ang), math.sin(ang); L = 58
        if not 8 < x + ux * L < w - 8: ux = -ux
        if not 8 < y + uy * L < h - 8: uy = -uy
        d.line([x + ux * L, y + uy * L, x + ux * 14, y + uy * 14], fill=(255, 183, 3), width=3)
        d.polygon([x + ux * 7, y + uy * 7, x + ux * 20 - uy * 6.5, y + uy * 20 + ux * 6.5, x + ux * 20 + uy * 6.5, y + uy * 20 - ux * 6.5], fill=(255, 183, 3))
    full = Image.new('RGB', (S, S + 34), (20, 20, 24)); full.paste(im, ((S - w) // 2, (S - h) // 2)); d = ImageDraw.Draw(full)
    d.text((4, S + 2), f"{q['id']} {q['view']} {q['at']['s']} {q['type']}  {q['ask']}"[:62], fill=(255, 255, 255))
    d.text((4, S + 17), ('key: ' + q['label'])[:62], fill=(255, 200, 80)); return full
for i in range(0, len(qs), 6):
    sh = Image.new('RGB', (S * 3 + 8, (S + 34) * 2 + 4), (0, 0, 0))
    for j, q in enumerate(qs[i:i + 6]): sh.paste(tile(q), ((j % 3) * (S + 4), (j // 3) * (S + 38)))
    sh.save(os.path.join(out, 'sheet%02d.png' % (i // 6 + 1)))
print('sheets:', math.ceil(len(qs) / 6))
