#!/usr/bin/env python3
"""Make the small cadaver pictures (site/cadaver/thumbs, 240 px wide) for every picture in site/cadaver.
Run from the repo root after adding a cadaver picture:  python3 tools/make_thumbs.py   (needs: pip install pillow)"""
import os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'cadaver'); T = os.path.join(D, 'thumbs')
os.makedirs(T, exist_ok=True)
for n in sorted(os.listdir(D)):
    if not n.endswith('.jpg') or os.path.exists(os.path.join(T, n)): continue
    im = Image.open(os.path.join(D, n)).convert('RGB'); im = im.resize((240, round(im.height * 240 / im.width)), Image.LANCZOS)
    im.save(os.path.join(T, n), quality=78); print(n, im.size, os.path.getsize(os.path.join(T, n)))
