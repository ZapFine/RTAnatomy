#!/usr/bin/env python3
"""Apply a corrections file saved from the viewer's admin mode (viewer.html?admin=1) to the site.
  python3 tools/admin/apply_corrections.py rtanatomy-corrections-gyn-2026-12-17.json          # show what it would do
  python3 tools/admin/apply_corrections.py rtanatomy-corrections-gyn-2026-12-17.json --write  # change the outline file
The file holds: review (structure key -> {s: ok | fix | '', note}), and edits (voxel indexes and their new label ids) for ONE outline file.
After --write: run tools/check.py, look at the changed structures, update REVIEW.md from the printed review list, then commit."""
import sys, os, json, gzip, base64, struct
import numpy as np
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site')
d = json.load(open(sys.argv[1])); assert d.get('app') == 'rtanatomy-corrections', 'not a corrections file'
cid, seg = d['case'], os.path.basename(d['seg'])
info = json.load(open(os.path.join(SITE, cid + '_case.json')))
segs = [f for ph in (info.get('phases') or [info]) for f in ph['seg']]
assert seg in segs, f'{seg} is not an outline file of {cid}'
labels = json.load(open(os.path.join(SITE, info['labels']))); byid = {l['id']: l for l in labels}
for i, k in d['labels'].items():
    assert int(i) in byid and byid[int(i)]['key'] == k, f'label {i} ({k}) no longer matches the site: the outlines changed since the file was saved'
raw = bytearray(gzip.decompress(base64.b64decode(open(os.path.join(SITE, seg)).read())))
nx, ny, nz = struct.unpack_from('<3h', raw, 42); off = int(round(struct.unpack_from('<f', raw, 108)[0]))
assert [nx, ny, nz] == d['dims'], 'scan size differs'
sg = np.frombuffer(raw, np.uint8, nx * ny * nz, off).copy()
idx = np.frombuffer(base64.b64decode(d['edits']['idx']), '<u4'); val = np.frombuffer(base64.b64decode(d['edits']['val']), np.uint8)
assert len(idx) == len(val) == d['edits']['n'] and (len(idx) == 0 or idx.max() < sg.size)
assert set(np.unique(val)) <= set(byid) | {0}, 'file uses a label id the site does not have'
old = sg[idx].copy(); sg[idx] = val
print(f'{cid} / {seg}: {len(idx)} voxels changed')
touched = sorted(set(np.unique(old)) | set(np.unique(val)) - {0})
for i in touched:
    if i == 0: continue
    plus, minus = int((val == i).sum()), int((old == i).sum()); n = int((sg == i).sum())
    print(f'  {byid[i]["name"]}: +{plus} -{minus} voxels, now {n}')
    if n == 0: print('    WARNING: this structure is now empty'); continue
    v = np.where(sg == i)[0]; z, y, x = v // (nx * ny), v // nx % ny, v % nx
    j = np.argmin((z - z.mean()) ** 2 + (y - y.mean()) ** 2 + (x - x.mean()) ** 2)
    byid[i]['f'] = [round(float(x[j]) / nx, 4), round(float(y[j]) / ny, 4), round(float(z[j]) / nz, 4)]      # centre point follows the new shape
print('Review marks:')
for k, r in sorted(d.get('review', {}).items()):
    print(f'  [{ {"ok": "correct", "fix": "NEEDS FIXING"}.get(r.get("s"), "comment") }] {k}' + (f': {r["note"]}' if r.get('note') else ''))
if '--write' in sys.argv:
    raw[off:off + sg.size] = sg.tobytes()
    open(os.path.join(SITE, seg), 'w').write(base64.b64encode(gzip.compress(bytes(raw), 9, mtime=0)).decode())
    json.dump(labels, open(os.path.join(SITE, info['labels']), 'w'), ensure_ascii=False)
    print('written')
