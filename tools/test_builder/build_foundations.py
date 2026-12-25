#!/usr/bin/env python3
"""Writes the Foundations module test into site/tests.json (other tests in the file are kept).
The spotters are listed here; the MCQs live in site/mcq.json, tagged "m": "foundations" (see mcq_foundations.py).
Run from the repo root:  python3 tools/test_builder/build_foundations.py   then   python3 tools/test_builder/sheet.py foundations OUTDIR
There are no test scans (`_t`) yet, so the spotters use the module's four teaching scans on slices the lessons and the baseline test do not open.
liver phases: 0 plain, 1 arterial, 2 portal venous. wspine phases: 0 T2, 1 T1, 2 STIR."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol, qtools
OR, CT, CO, MR, PE = 'Planes and terms', 'CT numbers and windows', 'Contrast phases', 'MRI sequences', 'PET basics'
def G(**k): return dict(dict(case='gyn'), **k)
def L(p, **k): return dict(dict(case='liver', phase=p), **k)
def W(p, **k): return dict(dict(case='wspine', phase=p, view='sag'), **k)
def P(**k): return dict(dict(case='pet'), **k)
WN = ['Bone window', 'Soft tissue window', 'Lung window', 'Brain window', 'Inner ear window']
PH = ['Plain (no contrast)', 'Arterial', 'Portal venous', 'Excretory', 'Delayed']
SQ = ['T2', 'T1', 'STIR', 'FLAIR', 'Diffusion']
Q = [
 G(view='ax', s=334, span=5, type='tap', key='spleen', label='Spleen (patient\'s left)', ask='Tap the spleen. Think which side of the screen is the patient\'s left.', region=OR),
 G(view='cor', s=98, span=5, type='tap', key='kidney_right', label='Right kidney (coronal)', ask='Coronal view. Tap the patient\'s right kidney.', region=OR),
 G(view='sag', s=182, span=5, type='tap', key='urinary_bladder', label='Bladder (sagittal)', ask='Sagittal view of the pelvis. Tap the bladder.', region=OR),
 G(view='sag', s=196, win='bone', type='level', zoom=0.6, zkey='vertebrae_L4', key='vertebrae_L2', label='L2 vertebra (counting levels)', ask='Count up from the sacrum. Which vertebra is arrowed?', opts=['L1', 'L2', 'L3', 'L4', 'T12'], a=1, region=OR),
 G(view='ax', s=308, type='name', zoom=0.6, key='pancreas', label='Pancreas', ask='What is the arrowed retroperitoneal organ?', opts=['Pancreas', 'Duodenum', 'Left adrenal gland', 'Stomach', 'Spleen'], region=OR),
 G(view='ax', s=262, span=5, type='tap', key='iliopsoas_left', also=['iliopsoas_right'], label='Psoas', ask='Tap psoas on either side, just lateral to the vertebral body.', region=OR),
 G(view='ax', s=282, type='name', zoom=0.6, key='gallbladder', label='Gallbladder', ask='What is the arrowed structure, lying against the under surface of the liver?', opts=['Gallbladder', 'Right kidney', 'Portal vein', 'Inferior vena cava', 'Head of the pancreas'], region=OR),
 G(view='ax', s=212, win='bone', type='name', key='vertebrae_L4', label='Bone window', ask='Which window is this slice shown in? (The arrow is on a vertebra.)', opts=WN, region=CT),
 G(view='ax', s=242, type='name', key='iliopsoas_right', label='Soft tissue window', ask='Which window is this slice shown in? (The arrow is on muscle.)', opts=WN, a=1, region=CT),
 G(view='ax', s=74, span=5, type='tap', key='urinary_bladder', label='Bladder: urine near 0 HU', ask='Tap the organ filled with fluid that measures close to 0 HU.', region=CT),
 L(0, view='ax', s=136, type='name', key='aorta', label='Plain CT', ask='The arrow is on the aorta. Which phase is this CT?', opts=PH, region=CO),
 L(1, view='ax', s=168, type='name', key='aorta', label='Arterial phase', ask='The arrow is on the aorta. Which phase is this CT?', opts=PH, a=1, region=CO),
 L(2, view='ax', s=126, type='name', zoom=0.75, key='portal_vein_and_splenic_vein', label='Portal venous phase', ask='The arrow is on the portal vein or splenic vein. Which phase is this CT?', opts=PH, a=2, region=CO),
 L(1, view='ax', s=104, span=4, type='tap', key='aorta', label='Aorta (arterial phase)', ask='Arterial phase. Tap the aorta.', region=CO),
 L(1, view='ax', s=92, type='name', zoom=0.6, key='inferior_vena_cava', label='IVC (arterial phase)', ask='Arterial phase. What is the arrowed vessel?', opts=['Inferior vena cava', 'Aorta', 'Portal vein', 'Superior mesenteric artery', 'Right renal artery'], region=CO),
 L(2, view='ax', s=176, span=5, type='tap', key='spleen', label='Spleen (portal venous phase)', ask='Portal venous phase. Tap the spleen.', region=CO),
 L(2, view='ax', s=84, type='name', key='kidney_left', label='Left kidney', ask='Portal venous phase. What is the arrowed organ?', opts=['Left kidney', 'Spleen', 'Left adrenal gland', 'Descending colon', 'Tail of the pancreas'], region=CO),
 W(0, s=15, type='name', zoom=0.5, key='thecal_sac', rows=[0.7, 0.85], label='T2: CSF is bright', ask='The arrow is on CSF. Which sequence is this? (Look at the fat under the skin as well.)', opts=SQ, region=MR),
 W(1, s=19, type='name', zoom=0.5, key='thecal_sac', rows=[0.7, 0.85], label='T1: CSF is dark, fat is bright', ask='The arrow is on CSF. Which sequence is this?', opts=SQ, a=1, region=MR),
 W(2, s=15, type='name', zoom=0.5, key='vertebrae_L3', label='STIR: fatty marrow is dark', ask='The arrow is on a vertebral body. CSF is bright, and the fat under the skin and in the marrow is dark. Which sequence is this?', opts=SQ, a=2, region=MR),
 W(0, s=15, type='name', zoom=0.5, key='spinal_cord', rows=[0.3, 0.5], label='Spinal cord (T2)', ask='T2. What is the arrowed grey band?', opts=['Spinal cord', 'CSF', 'Posterior longitudinal ligament', 'Epidural fat', 'Ligamentum flavum'], region=MR),
 W(1, s=15, type='level', zoom=0.55, zkey='vertebrae_L5', key='vertebrae_L4', label='L4 vertebra (T1)', ask='T1. Count up from the sacrum. Which vertebra is arrowed?', opts=['L2', 'L3', 'L4', 'L5', 'S1'], a=2, region=MR),
 W(1, s=16, span=3, type='tap', zoom=0.5, key='vertebrae_C2', label='C2 (T1)', ask='T1. Tap C2, the starting point for counting down.', region=MR),
 W(0, s=19, type='level', zoom=0.5, key='disc_L5_S1', label='L5/S1 disc', ask='T2. Which disc is arrowed?', opts=['L2/L3', 'L3/L4', 'L4/L5', 'L5/S1', 'S1/S2'], a=3, region=MR),
 W(2, s=19, span=3, type='tap', zoom=0.6, key='sacrum', label='Sacrum (STIR)', ask='STIR. Tap the sacrum.', region=MR),
 P(view='ax', s=48, pet='pet', span=3, type='tap', key='urinary_bladder', label='Bladder (on PET)', ask='PET on its own. Tap the organ that is hot because FDG leaves the body through it.', region=PE),
 P(view='ax', s=228, pet='ct', type='name', key='aorta', label='Aorta: where blood pool is measured', ask='CT of a PET-CT. Blood pool uptake is measured in the arrowed structure. What is it?', opts=['Aorta', 'Superior vena cava', 'Oesophagus', 'Trachea', 'Pulmonary trunk'], region=PE),
 P(view='cor', s=106, pet='fused', type='name', key='liver', label='Liver: reference organ', ask='Fused PET-CT. What is the arrowed organ, used as a reference level for uptake?', opts=['Liver', 'Spleen', 'Stomach', 'Heart', 'Right kidney'], region=PE),
 P(view='ax', s=200, pet='ct', win='lung', type='name', key='lung_left', label='Lung window (PET-CT)', ask='Which window is this slice shown in?', opts=WN, a=2, region=CT),
 P(view='sag', s=132, pet='fused', span=4, type='tap', key='heart', label='Heart (sagittal PET-CT)', ask='Fused PET-CT, sagittal view. Tap the heart.', region=PE),
]
if __name__ == '__main__':
    out = qtools.build(Q, 'fs')
    path = os.path.join(vol.SITE, 'tests.json'); T = json.load(open(path))
    T['foundations'] = {'title': 'Foundations test', 'version': 1, 'mins': 20,
      'intro': 'Thirty questions on the basics: finding your way in each plane, CT numbers and windows, contrast phases, MRI sequences, PET and the planning CT. Some are on real scans and some are written. Each sitting draws a fresh set.',
      'wifi': 'The test loads several scans (up to about 105 MB in all), so use Wi-Fi if you can.',
      'review': True, 'pool': {'file': 'mcq.json', 'm': 'foundations'}, 'draw': {'spot': 12, 'mcq': 18}, 'questions': out}
    json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'spotters')
