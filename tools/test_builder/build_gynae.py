#!/usr/bin/env python3
"""Writes the gynae module test into site/tests.json (other tests in the file are kept).
The test's spotters (scan questions) are listed here. Its MCQs and clinical questions are not: they live in site/mcq.json,
tagged "m": "gynae" (clinical ones also have "set": "clinical" or "nodes"), and test.html adds them when the test starts.
Each sitting draws `draw` questions at random from the three pools.
Run from the repo root:  python3 tools/test_builder/build_gynae.py   then   python3 tools/test_builder/sheet.py gynae OUTDIR   (pictures of every spotter to check by eye)
There is no gynae test scan (gyn_t) yet, so the spotters use the teaching scan on slices and planes the lessons and the baseline test do not open.
When gyn_t arrives, point these at it, choose new slices, re-check every picture and raise `version`."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol, qtools
VE, BO, MU, OR, NO = 'Vessels', 'Bones and landmarks', 'Muscles', 'Organs', 'Nodal regions and spaces'
G = dict(case='gyn')
NODES = ['Obturator', 'Internal iliac', 'External iliac', 'Common iliac', 'Presacral', 'Inguinal']
def nodeq(key, s, name, **kw):
    o = [name] + [n for n in NODES if n != name][:4]
    return dict(G, view='ax', s=s, type='level', mark='outline', key=key, label=name + ' nodal region', ask='The outlined area is which nodal region?', opts=o, region=NO, **kw)
Q = [
 dict(G, view='ax', s=250, type='name', zoom=0.5, key='aorta', label='Abdominal aorta', ask='What is the arrowed vessel?',
      opts=['Abdominal aorta', 'Inferior vena cava', 'Superior mesenteric artery', 'Left renal vein', 'Left common iliac artery'], region=VE),
 dict(G, view='cor', s=140, type='tap', key='inferior_vena_cava', label='Inferior vena cava', ask='Tap the inferior vena cava.', region=VE),
 dict(G, view='ax', s=186, type='name', zoom=0.5, key='common_iliac_vein_left', label='Left common iliac vein', ask='What is the arrowed vessel?',
      opts=['Left common iliac vein', 'Left common iliac artery', 'Right common iliac artery', 'Inferior vena cava', 'Left internal iliac artery'], region=VE),
 dict(G, view='ax', s=212, type='tap', zoom=0.5, zkey='vertebrae_L5', key='common_iliac_artery_right', label='Right common iliac artery', ask='Tap the right common iliac artery.', region=VE),
 dict(G, view='ax', s=160, type='name', zoom=0.5, key='internal_iliac_artery_right', label='Internal iliac artery', ask='What is the arrowed vessel?',
      opts=['Internal iliac artery', 'External iliac artery', 'External iliac vein', 'Common iliac artery', 'Ureter'], region=VE),
 dict(G, view='ax', s=90, type='name', zoom=0.55, key='external_iliac_vein_left', label='External iliac vein', ask='What is the arrowed vessel?',
      opts=['External iliac vein', 'External iliac artery', 'Internal iliac vein', 'Obturator artery', 'Femoral nerve'], region=VE),
 dict(G, view='ax', s=136, type='tap', key='external_iliac_artery_left', also=['external_iliac_artery_right'], label='External iliac artery', ask='Tap an external iliac artery.', region=VE),
 dict(G, view='sag', s=218, type='name', ang=180, key='sacral_promontory', label='Sacral promontory', ask='What is the arrowed landmark?',
      opts=['Sacral promontory', 'Coccyx', 'Pubic symphysis', 'L4/L5 disc', 'Ischial spine'], region=BO),
 dict(G, view='sag', s=192, win='bone', type='level', key='vertebrae_L4', label='L4 vertebra (counting levels)', ask='Which vertebra is arrowed?',
      opts=['L2', 'L3', 'L4', 'L5', 'S1'], a=2, region=BO),
 dict(G, view='ax', s=138, win='bone', type='name', zoom=0.6, key='sacroiliac_joint', label='Sacroiliac joint', ask='What is the arrowed joint?',
      opts=['Sacroiliac joint', 'Hip joint', 'L5/S1 facet joint', 'Pubic symphysis', 'Sacrococcygeal joint'], region=BO),
 dict(G, view='ax', s=66, win='bone', type='name', zoom=0.6, key='ischial_spine_left', label='Ischial spine', ask='What is the arrowed piece of bone?',
      opts=['Ischial spine', 'Ischial tuberosity', 'Coccyx', 'Lesser trochanter', 'Superior pubic ramus'], region=BO),
 dict(G, view='ax', s=22, win='bone', type='name', zoom=0.6, key='ischial_tuberosity_right', label='Ischial tuberosity', ask='What is the arrowed piece of bone?',
      opts=['Ischial tuberosity', 'Ischial spine', 'Lesser trochanter', 'Coccyx', 'Pubic tubercle'], region=BO),
 dict(G, view='cor', s=112, win='bone', type='tap', key='greater_trochanter_right', also=['greater_trochanter_left'], label='Greater trochanter', ask='Tap a greater trochanter.', region=BO),
 dict(G, view='ax', s=34, win='bone', type='name', zoom=0.5, key='pubic_symphysis', label='Pubic symphysis', ask='What is arrowed?',
      opts=['Pubic symphysis', 'Sacroiliac joint', 'Obturator foramen', 'Hip joint', 'Ischial tuberosity'], region=BO),
 dict(G, view='cor', s=88, win='bone', type='name', key='iliac_crest_left', label='Iliac crest', ask='What is the arrowed part of the hip bone?',
      opts=['Iliac crest', 'Ischial tuberosity', 'Acetabulum', 'Superior pubic ramus', 'Ischial spine'], region=BO),
 dict(G, view='ax', s=70, type='tap', key='obturator_internus_right', also=['obturator_internus_left'], label='Obturator internus', ask='Tap an obturator internus muscle.', region=MU),
 dict(G, view='ax', s=125, type='name', zoom=0.6, key='iliopsoas_right', label='Iliopsoas', ask='What is the arrowed muscle?',
      opts=['Iliopsoas', 'Gluteus minimus', 'Piriformis', 'Obturator internus', 'Rectus abdominis'], region=MU),
 dict(G, view='ax', s=140, type='name', key='gluteus_medius_right', label='Gluteus medius', ask='What is the arrowed muscle?',
      opts=['Gluteus medius', 'Gluteus maximus', 'Iliopsoas', 'Piriformis', 'Erector spinae'], region=MU),
 dict(G, view='sag', s=180, type='tap', key='urinary_bladder', label='Bladder', ask='Tap the bladder.', region=OR),
 dict(G, view='sag', s=199, type='name', rows=(0.55, 0.72), key='uterus', label='Uterus', ask='What is the arrowed organ?',
      opts=['Uterus', 'Bladder', 'Rectum', 'Sigmoid colon', 'Small bowel'], region=OR),
 dict(G, view='ax', s=170, type='name', key='small_bowel', label='Small bowel', ask='What is arrowed?',
      opts=['Small bowel', 'Uterus', 'Bladder', 'Psoas muscle', 'Common iliac vein'], region=OR),
 dict(G, view='cor', s=104, type='name', key='kidney_right', label='Right kidney', ask='What is the arrowed organ?',
      opts=['Right kidney', 'Liver', 'Spleen', 'Right adrenal gland', 'Gallbladder'], region=OR),
 nodeq('nodes_obturator_left', 108, 'Obturator', zoom=0.6),
 nodeq('nodes_common_iliac_right', 208, 'Common iliac', zoom=0.6),
 nodeq('nodes_inguinal_right', 30, 'Inguinal', zoom=0.6),
 nodeq('nodes_internal_iliac_left', 128, 'Internal iliac', zoom=0.6),
 nodeq('nodes_external_iliac_left', 112, 'External iliac', zoom=0.6),
 dict(G, view='ax', s=25, type='level', mark='outline', zoom=0.6, key='space_ischioanal_left', label='Ischioanal fossa', ask='The outlined area is which space?',
      opts=['Ischioanal (ischiorectal) fossa', 'Mesorectum', 'Presacral space', 'Parametrium', 'Femoral triangle'], region=NO),
 dict(G, view='ax', s=86, type='level', mark='outline', zoom=0.6, key='space_mesorectum', label='Mesorectum', ask='The outlined area is which space?',
      opts=['Mesorectum', 'Ischioanal (ischiorectal) fossa', 'Parametrium', 'Obturator nodal region', 'Pouch of Douglas'], region=NO),
 dict(G, view='ax', s=72, win='bone', type='name', zoom=0.6, key='femoral_head_right', label='Femoral head', ask='What is the arrowed bone?',
      opts=['Femoral head', 'Acetabulum', 'Greater trochanter', 'Ischium', 'Pubis'], region=BO),
]
if __name__ == '__main__':
    out = qtools.build(Q, 'gs')
    path = os.path.join(vol.SITE, 'tests.json'); T = json.load(open(path))
    T['gynae'] = {'title': 'Gynae pelvis test', 'version': 1, 'mins': 20,
      'intro': 'Thirty questions on the gynae pelvis: structures to find or name on the scan, questions on anatomy as seen on imaging, and clinical questions on nodal regions and their borders. Each sitting draws a fresh set.',
      'wifi': 'The test loads the female pelvis scan (about 20 MB), so use Wi-Fi if you can.',
      'review': True, 'pool': {'file': 'mcq.json', 'm': 'gynae'}, 'draw': {'spot': 12, 'mcq': 12, 'clinical': 6}, 'questions': out}
    json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'spotters')
