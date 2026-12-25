#!/usr/bin/env python3
"""Writes the "baseline" test into site/tests.json from the list below (other tests in the file are kept).
Each question names a scan, a plane and a slice. For arrow questions the arrow tip is put at the deepest
point of the structure's outline on that slice (or the deepest point inside `rows`/`cols`, given as fractions of the picture).
Run from the repo root:  python3 tools/test_builder/build_baseline.py   then   python3 tools/test_builder/take.py baseline OUTDIR   (takes the test at phone size and saves a picture of every question)
Slices were chosen to differ from the slices and planes the lessons open. When a test scan (id ending _t) arrives for a
region, point that region's questions at it and choose new slices."""
import json, os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol
FP, MP, SP, HN, AT, PT = 'Female pelvis', 'Male pelvis', 'Spine', 'Head and neck', 'Abdomen and thorax', 'PET-CT'
Q = [
 # female pelvis and abdomen (gyn)
 dict(case='gyn', view='cor', s=117, type='tap', key='uterus', label='Uterus', ask='Tap the uterus.', region=FP),
 dict(case='gyn', view='ax', s=110, type='name', zoom=0.55, key='external_iliac_artery_right', label='External iliac artery', ask='What is the arrowed vessel?',
      opts=['External iliac artery', 'External iliac vein', 'Internal iliac artery', 'Common iliac artery', 'Femoral artery'], region=FP),
 dict(case='gyn', view='ax', s=95, span=6, type='tap', key='rectum', label='Rectum', ask='Tap the rectum.', region=FP),
 dict(case='gyn', view='ax', s=58, type='name', zoom=0.6, key='obturator_internus_left', label='Obturator internus', ask='What is the arrowed muscle?',
      opts=['Obturator internus', 'Piriformis', 'Levator ani', 'Iliopsoas', 'Pectineus'], region=FP),
 dict(case='gyn', view='ax', s=150, type='level', mark='outline', zoom=0.6, key='nodes_presacral', label='Presacral nodal region', ask='The outlined area is which pelvic nodal region?',
      opts=['Presacral', 'Obturator', 'Internal iliac', 'External iliac', 'Common iliac'], region=FP),
 dict(case='gyn', view='cor', s=118, type='tap', key='femoral_head_left', also=['femoral_head_right'], label='Femoral head', ask='Tap a femoral head.', region=FP),
 dict(case='gyn', view='ax', s=272, type='tap', zoom=0.6, zkey='aorta', key='inferior_vena_cava', label='Inferior vena cava', ask='Tap the inferior vena cava.', region=AT),
 # male pelvis (mpelvis)
 dict(case='mpelvis', view='ax', s=60, type='tap', key='prostate', label='Prostate', ask='Tap the prostate.', region=MP),
 dict(case='mpelvis', view='ax', s=84, type='name', zoom=0.55, key='seminal_vesicles', label='Seminal vesicle', ask='What is the arrowed structure?',
      opts=['Seminal vesicle', 'Prostate', 'Bladder', 'Rectum', 'Ureter'], region=MP),
 dict(case='mpelvis', view='sag', s=185, type='tap', key='urinary_bladder_male', label='Bladder', ask='Tap the bladder.', region=MP),
 dict(case='mpelvis', view='cor', s=77, type='name', zoom=0.7, key='anal_canal', label='Anal canal', ask='What is the arrowed structure?',
      opts=['Anal canal', 'Rectum', 'Prostate', 'Penile bulb', 'Sigmoid colon'], region=MP),
 dict(case='mpelvis', view='ax', s=59, type='name', ang=25, zoom=0.55, key='femoral_vein_right', label='Femoral vein', ask='What is the arrowed vessel?',
      opts=['Femoral vein', 'Femoral artery', 'Great saphenous vein', 'External iliac vein', 'Obturator vein'], region=MP),
 # lumbar spine CT (lspine)
 dict(case='lspine', view='ax', s=249, win='bone', span=5, type='tap', zoom=0.5, zkey='body_L3', key='pedicle_L3_left', also=['pedicle_L3_right'], label='Pedicle', ask='Tap a pedicle of this vertebra.', region=SP),
 dict(case='lspine', view='ax', s=222, win='bone', type='name', zoom=0.5, key='facet_L3_L4_left', label='Facet joint', ask='What is the arrowed joint?',
      opts=['Facet (zygapophyseal) joint', 'Sacroiliac joint', 'Costovertebral joint', 'Uncovertebral joint', 'Intervertebral disc'], region=SP),
 dict(case='lspine', view='sag', s=168, win='bone', type='level', key='disc_L3_L4', label='L3/L4 disc (counting levels)', ask='Which disc is arrowed?',
      opts=['L1/L2', 'L2/L3', 'L3/L4', 'L4/L5', 'L5/S1'], a=2, region=SP),
 # lumbar spine MRI (lmri)
 dict(case='lmri', view='sag', s=106, type='name', key='cauda_equina', rows=(0.38, 0.52), label='Cauda equina', ask='This is a T2 MRI of the lumbar spine. What is arrowed?',
      opts=['Cauda equina', 'Conus medullaris', 'Spinal cord', 'Epidural fat', 'Intervertebral disc'], region=SP),
 dict(case='lmri', view='sag', s=104, span=4, type='tap', key='conus', label='Conus medullaris', ask='Tap the conus medullaris.', region=SP),
 dict(case='lmri', view='sag', s=94, span=4, type='tap', key='disc_L5_S1', label='L5/S1 disc', ask='Tap the L5/S1 disc.', region=SP),
 # cervical spine CT (cspine)
 dict(case='cspine', view='sag', s=110, win='bone', type='name', ang=-10, zoom=0.6, key='dens_C2', label='Dens of C2', ask='What is the arrowed piece of bone?',
      opts=['Dens (odontoid peg) of C2', 'Anterior arch of C1', 'Body of C3', 'Clivus', 'Posterior arch of C1'], region=SP),
 dict(case='cspine', view='ax', s=165, win='bone', type='name', zoom=0.4, ang=-60, key='tforamen_C5_left', label='Transverse foramen', ask='What is the arrowed opening?',
      opts=['Transverse foramen', 'Neural (intervertebral) foramen', 'Vertebral (spinal) canal', 'Facet joint', 'Jugular foramen'], region=SP),
 dict(case='cspine', view='sag', s=112, win='bone', type='level', key='body_C5', label='C5 vertebral body (counting levels)', ask='Which vertebral body is arrowed?',
      opts=['C3', 'C4', 'C5', 'C6', 'C7'], a=2, region=SP),
 # head and neck (headneck)
 dict(case='headneck', view='ax', s=92, type='tap', zoom=0.6, zkey='trachea', key='thyroid_gland', label='Thyroid gland', ask='Tap the thyroid gland.', region=HN),
 dict(case='headneck', view='ax', s=172, type='name', zoom=0.7, key='submandibular_gland_left', label='Submandibular gland', ask='What is the arrowed structure?',
      opts=['Submandibular gland', 'Parotid gland', 'Sublingual gland', 'Palatine tonsil', 'Thyroid lobe'], region=HN),
 dict(case='headneck', view='ax', s=120, type='name', zoom=0.6, key='internal_jugular_vein_right', label='Internal jugular vein', ask='What is the arrowed vessel?',
      opts=['Internal jugular vein', 'Common carotid artery', 'External jugular vein', 'Vertebral artery', 'Anterior jugular vein'], region=HN),
 dict(case='headneck', view='ax', s=146, type='tap', key='sternocleidomastoid_left', also=['sternocleidomastoid_right'], label='Sternocleidomastoid', ask='Tap a sternocleidomastoid muscle.', region=HN),
 dict(case='headneck', view='sag', s=205, type='level', key='oropharynx', rows=(0.41, 0.48), label='Oropharynx', ask='The arrow tip is in which part of the airway?',
      opts=['Oropharynx', 'Nasopharynx', 'Hypopharynx', 'Larynx', 'Trachea'], region=HN),
 dict(case='headneck', view='ax', s=130, type='name', zoom=0.5, ang=180, key='thyroid_cartilage', label='Thyroid cartilage', ask='What is the arrowed structure?',
      opts=['Thyroid cartilage', 'Cricoid cartilage', 'Hyoid bone', 'Epiglottis', 'First tracheal ring'], region=HN),
 # PET-CT (pet)
 dict(case='pet', view='ax', s=206, pet='ct', type='name', zoom=0.6, key='esophagus', label='Oesophagus', ask='What is the arrowed structure?',
      opts=['Oesophagus', 'Trachea', 'Azygos vein', 'Descending aorta', 'Left main bronchus'], region=AT),
 dict(case='pet', view='ax', s=144, pet='fused', type='name', zoom=0.7, key='collecting_left', label='Urine in the renal pelvis (normal FDG)', ask='Fused PET-CT. What is the arrowed bright spot?',
      opts=['Urine in the renal pelvis', 'Adrenal gland', 'Para-aortic lymph node', 'Tail of the pancreas', 'Loop of small bowel'], region=PT),
 dict(case='pet', view='cor', s=120, pet='pet', type='tap', key='liver', label='Liver (on PET)', ask='This is the PET on its own. Tap the liver.', region=PT),
]
def point(C, q):
    lab = vol.cut(C['sg'], q['view'], q['s']); m = np.isin(lab, [C['byKey'][k]['id'] for k in [q['key']] + q.get('also', [])])
    if not m.any(): raise SystemExit(f"{q['case']} {q['key']}: not on {q['view']} slice {q['s']}")
    H, W = m.shape; mm = m.copy()
    if q.get('rows'): mm[:int(q['rows'][0] * H)] = False; mm[int(q['rows'][1] * H):] = False
    if q.get('cols'): mm[:, :int(q['cols'][0] * W)] = False; mm[:, int(q['cols'][1] * W):] = False
    dt = ndi.distance_transform_edt(m) * mm; r, c = np.unravel_index(dt.argmax(), dt.shape)
    if not mm[r, c]: raise SystemExit(f"{q['case']} {q['key']}: nothing inside rows/cols")
    return [round((c + 0.5) / W, 4), round((r + 0.5) / H, 4)]
def box(C, q, p):
    """the part of the picture to show: the body without the air round it, or (zoom) a smaller window round the arrow or round `zkey`"""
    g = vol.grey(C, q['view'], q['s'], 'soft'); H, W = g.shape; sx, sy = vol.aspect(C['pix'], q['view'])
    lb, n = ndi.label(ndi.binary_opening(g > (40 if C['info'].get('mr') else 60), iterations=2))
    if not n: return None
    big = lb == (np.bincount(lb.ravel())[1:].argmax() + 1); rr, cc = np.nonzero(big); pad = 0.03
    x0, x1, y0, y1 = cc.min() / W - pad, (cc.max() + 1) / W + pad, rr.min() / H - pad, (rr.max() + 1) / H + pad
    if q.get('zoom'):
        cx, cy = p
        if q.get('zkey'):
            r2, c2 = np.nonzero(vol.cut(C['sg'], q['view'], q['s']) == C['byKey'][q['zkey']]['id']); cx, cy = (c2.mean() + .5) / W, (r2.mean() + .5) / H
        w = (x1 - x0) * q['zoom']; h = min(y1 - y0, max((y1 - y0) * q['zoom'], w * W * sx / (H * sy) * 0.8))   # never much wider than tall: a phone screen is narrow
        x0n = min(max(cx - w / 2, x0), x1 - w); y0n = min(max(cy - h / 2, y0), y1 - h); x0, x1, y0, y1 = x0n, x0n + w, y0n, y0n + h
    return [round(max(0, x0), 4), round(max(0, y0), 4), round(min(1, x1), 4), round(min(1, y1), 4)]
out = []
for i, q in enumerate(Q):
    C = vol.case(q['case'], q.get('phase', 0)); at = {'s': q['s']}
    mark = q.get('mark') or ('none' if q['type'] == 'tap' else 'arrow')
    p = point(C, q)
    if mark == 'arrow': at['p'] = p
    bx = box(C, q, p)
    if bx: at['box'] = bx
    if 'span' in q: at['span'] = q['span']
    if 'ang' in q: at['ang'] = q['ang']
    o = {'id': 'b%02d' % (i + 1), 'case': q['case'], 'view': q['view'], 'at': at, 'type': q['type'], 'key': q['key'], 'label': q['label'], 'ask': q['ask'], 'region': q['region'], 'mark': mark}
    for k in ('also', 'win', 'pet', 'phase'):
        if k in q: o[k] = q[k]
    if 'opts' in q: o['opts'] = q['opts']; o['a'] = q.get('a', 0)
    out.append(o)
path = os.path.join(vol.SITE, 'tests.json')
T = json.load(open(path)) if os.path.exists(path) else {}
T['baseline'] = {'title': 'Baseline test', 'version': 3, 'mins': 15,
  'intro': 'Thirty questions on real scans, to take before any teaching. It shows what you already know and gives you a score to beat later.',
  'wifi': 'The test loads seven scans (about 135 MB in all), so use Wi-Fi if you can.', 'questions': out}
json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'questions')
