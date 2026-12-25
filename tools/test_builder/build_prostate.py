#!/usr/bin/env python3
"""Writes the prostate module test into site/tests.json (other tests in the file are kept). Spotters are listed here; the MCQs and clinical questions
live in site/mcq.json ("m": "prostate"; written by mcq_prostate.py). Each sitting draws `draw` questions at random from the three pools.
Run from the repo root:  python3 tools/test_builder/build_prostate.py   then   python3 tools/test_builder/sheet.py prostate OUTDIR
There is no male pelvis test scan yet, so the spotters use the teaching scans on slices and planes the lessons and the baseline test do not open."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol, qtools
ZO, AP, OA, VE, NO = 'Prostate and seminal vesicles', 'Apex, urethra and penile bulb', 'Organs at risk and pelvic floor', 'Vessels', 'Nodal regions and spaces'
C, M, N = dict(case='mpelvis'), dict(case='pmri'), dict(case='mmri')
NODES = ['Obturator', 'Internal iliac', 'External iliac', 'Common iliac', 'Presacral', 'Inguinal']
def name(base, view, s, key, label, wrong, region, ask='What is arrowed?', a=0, **kw):
    o = list(wrong); o.insert(a, label); return dict(base, view=view, s=s, type='name', key=key, label=label, ask=ask, opts=o, a=a, region=region, **kw)
def tap(base, view, s, key, label, region, **kw): return dict(base, view=view, s=s, type='tap', key=key, label=label, ask='Tap the ' + label[0].lower() + label[1:] + '.', region=region, **kw)
def node(s, key, label, a, view='ax', **kw):
    o = [n for n in NODES if n != label][:4]; o.insert(a, label)
    return dict(C, view=view, s=s, type='level', mark='outline', key=key, label=label + ' nodal region', ask='The outlined area is which nodal region?', opts=o, a=a, region=NO, **kw)
Q = [
 tap(M, 'ax', 41, 'prostate_pz_mr', 'Peripheral zone', ZO, zoom=0.5),
 name(M, 'ax', 57, 'prostate_tz_mr', 'Transition zone', ['Peripheral zone', 'Seminal vesicle', 'Bladder', 'Neurovascular bundle'], ZO, a=2, zoom=0.5, cols=(0.53, 0.65), ask='Which part of the prostate is arrowed?'),
 name(M, 'ax', 79, 'seminal_vesicles_mr', 'Seminal vesicle', ['Peripheral zone', 'Ureter', 'Pelvic lymph node', 'Small bowel'], ZO, a=1, zoom=0.5),
 name(M, 'ax', 49, 'prostate_pz_mr', 'Peripheral zone', ['Transition zone', 'Anterior stroma', 'Neurovascular bundle', 'Seminal vesicle'], ZO, a=3, zoom=0.5, cols=(0.53, 0.75)),
 tap(M, 'sag', 128, 'urinary_bladder_mr', 'Bladder', OA),
 name(M, 'ax', 40, 'levator_ani_left', 'Levator ani', ['Obturator internus', 'Piriformis', 'Gluteus maximus', 'External sphincter'], OA, a=0, zoom=0.5, rows=(0.45, 0.61), ask='What is the arrowed muscle?'),
 name(M, 'ax', 58, 'nvb_region_right', 'Neurovascular bundle region', ['Seminal vesicle', 'Obturator nodal region', 'Ischioanal fossa', 'Mesorectum'], ZO, a=4, zoom=0.45, ask='What lies at the arrow, between prostate, rectum and levator ani?'),
 name(M, 'ax', 14, 'membranous_urethra', 'Membranous urethra', ['Prostate apex', 'Penile bulb', 'Anal canal', 'Dorsal vein'], AP, a=1, zoom=0.5),
 tap(M, 'ax', 70, 'obturator_internus_left', 'Left obturator internus', OA),
 name(N, 'sag', 124, 'penile_bulb', 'Penile bulb', ['Prostate apex', 'Anal canal', 'Pubic symphysis', 'Membranous urethra'], AP, a=2, phase=1),
 tap(N, 'sag', 130, 'prostate_mmr', 'Prostate', ZO, phase=1),
 name(N, 'sag', 129, 'membranous_urethra', 'Membranous urethra', ['Penile bulb', 'Ejaculatory duct', 'Bladder neck', 'Seminal vesicle'], AP, a=3, phase=1, rows=(0.67, 0.73), ang=180),
 name(N, 'ax', 26, 'penile_bulb', 'Penile bulb', ['Prostate', 'Membranous urethra', 'Pubic symphysis', 'Rectum'], AP, a=4, zoom=0.5, phase=0),
 name(N, 'ax', 114, 'seminal_vesicles_mmr', 'Seminal vesicle', ['Lymph node', 'Prostate', 'Ureter', 'Rectum'], ZO, a=0, zoom=0.5, phase=0),
 name(N, 'cor', 118, 'levator_ani_right', 'Levator ani', ['Obturator internus', 'Iliopsoas', 'Obturator externus', 'Gluteus maximus'], OA, a=2, zoom=0.6, phase=2, ask='What is the arrowed muscle?'),
 name(N, 'cor', 128, 'obturator_internus_left', 'Obturator internus', ['Levator ani', 'Piriformis', 'Iliopsoas', 'Gluteus medius'], OA, a=1, phase=2, ask='What is the arrowed muscle?'),
 tap(N, 'sag', 126, 'anal_canal_mmr', 'Anal canal', OA, phase=1),
 name(N, 'sag', 129, 'pubic_symphysis', 'Pubic symphysis', ['Prostate', 'Penile bulb', 'Coccyx', 'Bladder'], AP, a=3, phase=1),
 name(C, 'cor', 104, 'prostate', 'Prostate', ['Bladder', 'Rectum', 'Seminal vesicles', 'Anal canal'], ZO, a=1, zoom=0.6),
 name(C, 'ax', 89, 'seminal_vesicles', 'Seminal vesicles', ['Prostate', 'Sigmoid colon', 'Ureters', 'Bladder'], ZO, a=4, zoom=0.5, cols=(0.3, 0.47)),
 name(C, 'sag', 180, 'rectum_male', 'Rectum', ['Sigmoid colon', 'Bladder', 'Small bowel', 'Seminal vesicles'], OA, a=2),
 name(C, 'ax', 54, 'obturator_internus_right', 'Obturator internus', ['Levator ani', 'Obturator externus', 'Iliopsoas', 'Gluteus maximus'], OA, a=0, zoom=0.6, ask='What is the arrowed muscle?'),
 name(C, 'cor', 113, 'femoral_head_left', 'Femoral head', ['Greater trochanter', 'Ischial tuberosity', 'Pubic body', 'Lesser trochanter'], OA, a=3, win='bone'),
 name(C, 'ax', 112, 'external_iliac_vein_left', 'External iliac vein', ['External iliac artery', 'Internal iliac artery', 'Obturator artery', 'Femoral nerve'], VE, a=2, zoom=0.5, ask='What is the arrowed vessel?'),
 tap(C, 'ax', 186, 'common_iliac_artery_left', 'Left common iliac artery', VE, zoom=0.6),
 name(C, 'ax', 142, 'internal_iliac_artery_right', 'Internal iliac artery', ['Common iliac vein', 'External iliac artery', 'Ureter', 'External iliac vein'], VE, a=1, zoom=0.5, ask='What is the arrowed vessel?'),
 node(96, 'nodes_obturator_male_left', 'Obturator', 3, zoom=0.6),
 node(126, 'nodes_external_iliac_male_right', 'External iliac', 0, zoom=0.6),
 node(135, 'nodes_presacral_male', 'Presacral', 4, zoom=0.6),
 dict(C, view='ax', s=28, type='level', mark='outline', zoom=0.6, key='space_ischioanal_male_right', label='Ischioanal fossa', ask='The outlined area is which space?', opts=['Mesorectum', 'Retropubic space', 'Ischioanal (ischiorectal) fossa', 'Presacral space', 'Femoral triangle'], a=2, region=NO),
]
if __name__ == '__main__':
    out = qtools.build(Q, 'prs'); path = os.path.join(vol.SITE, 'tests.json'); T = json.load(open(path))
    T['prostate'] = {'title': 'Prostate and male pelvis test', 'version': 1, 'mins': 20,
      'intro': 'Thirty questions on the prostate and male pelvis: structures to find or name on CT and MRI, questions on anatomy as seen on imaging, and clinical questions on staging, organs at risk and nodal regions. Each sitting draws a fresh set.',
      'wifi': 'The test loads up to three male pelvis scans (about 50 MB in all), so use Wi-Fi if you can.',
      'review': True, 'pool': {'file': 'mcq.json', 'm': 'prostate'}, 'draw': {'spot': 12, 'mcq': 12, 'clinical': 6}, 'questions': out}
    json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'spotters')
