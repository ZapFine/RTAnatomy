#!/usr/bin/env python3
"""Writes the PET-CT module test into site/tests.json (other tests in the file are kept).
The test's spotters (scan questions) are listed here. Its MCQs and clinical questions live in site/mcq.json, tagged "m": "pet"
(clinical ones also have "set": "clinical"; see mcq_pet.py), and test.html adds them when the test starts.
Each sitting draws `draw` questions at random from the three pools.
Run from the repo root:  python3 tools/test_builder/build_pet.py   then   python3 tools/test_builder/sheet.py pet OUTDIR   (pictures of every spotter to check by eye)
There is no PET-CT test scan (`pet_t`) yet, so the spotters use the teaching scan on slices or planes the lessons and the baseline test
do not open. When a test scan arrives, point these at it, choose new slices, re-check every picture and raise `version`.
`pet` is the picture shown: 'ct' (CT alone), 'pet' (PET alone, black on white) or 'fused'."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol, qtools
AN, NU, AB = 'Anatomy on the CT of a PET-CT', 'Normal uptake', 'Abnormal or not'
def P(**k): return dict(dict(case='pet'), **k)
Q = [
 # the CT on its own
 P(view='ax', s=252, pet='ct', type='name', zoom=0.5, key='trachea', label='Trachea', ask='CT alone. What is the arrowed structure?', opts=['Trachea', 'Oesophagus', 'Right main bronchus', 'Thyroid', 'Brachiocephalic vein'], region=AN),
 P(view='ax', s=188, pet='ct', span=5, type='tap', key='aorta', label='Descending aorta', ask='CT alone. Tap the descending aorta.', region=AN),
 P(view='cor', s=80, pet='ct', type='name', zoom=0.6, key='spleen', label='Spleen', ask='CT alone. What is the arrowed organ?', opts=['Spleen', 'Left kidney', 'Stomach', 'Liver', 'Tail of the pancreas'], region=AN),
 P(view='ax', s=121, pet='ct', span=4, type='tap', key='gallbladder', label='Gallbladder', ask='CT alone. Tap the gallbladder.', region=AN),
 P(view='ax', s=140, pet='ct', type='name', key='stomach', label='Stomach', ask='CT alone. What is the arrowed organ?', opts=['Stomach', 'Spleen', 'Transverse colon', 'Left lobe of the liver', 'Pancreas'], region=AN),
 P(view='sag', s=124, pet='ct', win='bone', type='level', zoom=0.5, key='vertebrae_L5', label='L5 vertebra (counting levels)', ask='CT alone. Which vertebra is arrowed?', opts=['L2', 'L3', 'L4', 'L5', 'S1'], a=3, region=AN),
 P(view='ax', s=100, pet='ct', span=6, type='tap', key='iliopsoas_right', also=['iliopsoas_left'], label='Psoas', ask='CT alone. Tap psoas on either side.', region=AN),
 P(view='ax', s=266, pet='ct', type='name', zoom=0.5, key='thyroid_gland', label='Thyroid', ask='CT alone. What is the arrowed gland?', opts=['Thyroid', 'Submandibular gland', 'Thymus', 'Parotid gland', 'Parathyroid gland'], region=AN),
 P(view='sag', s=122, pet='ct', span=5, type='tap', key='sacrum', label='Sacrum', ask='CT alone. Tap the sacrum.', region=AN),
 P(view='cor', s=78, pet='ct', span=5, type='tap', key='kidney_left', label='Left kidney', ask='CT alone. Tap the left kidney.', region=AN),
 P(view='ax', s=222, pet='ct', win='lung', span=4, type='tap', key='tumour', label='Lung mass on CT', ask='CT alone, lung windows. Tap the mass in the lung.', region=AB),
 P(view='ax', s=178, pet='ct', type='name', zoom=0.5, key='esophagus', label='Oesophagus', ask='CT alone. What is the arrowed structure?', opts=['Oesophagus', 'Trachea', 'Descending aorta', 'Azygos vein', 'Thoracic duct'], region=AN),
 P(view='cor', s=96, pet='ct', span=5, type='tap', zoom=0.6, key='stomach', label='Stomach', ask='CT alone. Tap the stomach.', region=AN),
 P(view='ax', s=156, pet='ct', span=5, type='tap', key='spleen', label='Spleen', ask='CT alone. Tap the spleen.', region=AN),
 P(view='cor', s=84, pet='ct', type='name', zoom=0.6, rows=[0.58, 0.68], key='iliopsoas_left', label='Psoas (iliopsoas)', ask='CT alone. What is the arrowed muscle?', opts=['Psoas', 'Quadratus lumborum', 'Erector spinae', 'Gluteus medius', 'Rectus abdominis'], region=AN),
 # the PET on its own
 P(view='cor', s=86, pet='pet', span=5, type='tap', key='urinary_bladder', label='Bladder (on PET)', ask='This is the PET on its own. Tap the bladder.', region=NU),
 P(view='cor', s=118, pet='pet', span=5, type='tap', key='heart', label='Heart (on PET)', ask='This is the PET on its own. Tap the heart.', region=NU),
 P(view='cor', s=68, pet='pet', type='name', key='collecting_right', label='Urine in the renal pelvis (on PET)', ask='PET on its own. What is the arrowed dark spot?', opts=['Urine in the right renal pelvis', 'Right adrenal gland', 'Gallbladder', 'A para-aortic lymph node', 'Head of the pancreas'], region=NU),
 P(view='ax', s=158, pet='pet', span=5, type='tap', key='liver', label='Liver (on PET)', ask='PET on its own. Tap the liver.', region=NU),
 P(view='sag', s=150, pet='pet', span=5, type='tap', key='tumour', also=['tumour_2'], label='Abnormal focus (on PET)', ask='PET on its own, seen from the side. Tap the abnormal hot spot in the chest.', region=AB),
 P(view='ax', s=140, pet='pet', span=4, type='tap', key='collecting_left', also=['collecting_right'], label='Urine in the renal pelvis (on PET)', ask='PET on its own. Tap the hot urine in either kidney.', region=NU),
 P(view='ax', s=195, pet='pet', type='name', key='heart', label='Heart muscle (on PET)', ask='PET on its own, through the chest. What is the arrowed uptake?', opts=['Heart muscle', 'Lung tumour', 'Oesophagus', 'Liver', 'Thymus'], region=NU),
 # fused
 P(view='sag', s=124, pet='fused', type='name', key='urinary_bladder', label='Urine in the bladder', ask='Fused PET-CT. What is the arrowed intense uptake?', opts=['Urine in the bladder', 'A tumour of the rectum', 'A tumour of the sacrum', 'Small bowel', 'A pelvic lymph node'], region=NU),
 P(view='ax', s=214, pet='fused', span=3, type='tap', key='tumour', label='Lung tumour (fused)', ask='Fused PET-CT. Tap the lung tumour.', region=AB),
 P(view='cor', s=90, pet='fused', type='name', key='tumour_2', label='Abnormal focus in the mediastinum', ask='Fused PET-CT. What best explains the arrowed hot focus?', opts=['Abnormal uptake, suspicious for a lymph node', 'Normal heart muscle', 'Urine', 'Normal thyroid', 'Normal bone marrow'], region=AB),
 P(view='cor', s=114, pet='fused', span=5, type='tap', key='liver', label='Liver: the upper reference level', ask='Fused PET-CT. Tap the organ used as the upper reference level for uptake.', region=NU),
 P(view='ax', s=234, pet='fused', span=4, type='tap', key='aorta', label='Aorta: the blood pool reference', ask='Fused PET-CT. Tap the vessel whose blood is used as the lower reference level (blood pool).', region=NU),
 P(view='ax', s=186, pet='fused', type='name', key='heart', label='Heart muscle uptake (normal)', ask='Fused PET-CT. What best explains the arrowed uptake?', opts=['Normal heart muscle', 'A tumour next to the heart', 'A mediastinal lymph node', 'Oesophagitis', 'Brown fat'], region=NU),
 P(view='cor', s=80, pet='fused', type='name', key='collecting_left', label='Urine in the renal pelvis (fused)', ask='Fused PET-CT. What is the arrowed hot spot?', opts=['Urine in the left renal pelvis', 'Left adrenal gland', 'A tumour of the kidney', 'A para-aortic lymph node', 'Splenic flexure of the colon'], region=NU),
 P(view='ax', s=52, pet='fused', span=4, type='tap', key='urinary_bladder', label='Bladder (fused)', ask='Fused PET-CT. Tap the hottest normal structure on this slice.', region=NU),
]
if __name__ == '__main__':
    out = qtools.build(Q, 'ps')
    path = os.path.join(vol.SITE, 'tests.json'); T = json.load(open(path))
    T['pet'] = {'title': 'PET-CT test', 'version': 1, 'mins': 20,
      'intro': 'Thirty questions on PET-CT: structures to find or name on the CT, the PET and the fused pictures, questions on normal uptake and pitfalls, and clinical questions on using PET-CT for staging and for drawing target volumes. Each sitting draws a fresh set.',
      'wifi': 'The test loads the PET-CT scan (about 12 MB), so use Wi-Fi if you can.',
      'review': True, 'pool': {'file': 'mcq.json', 'm': 'pet'}, 'draw': {'spot': 12, 'mcq': 12, 'clinical': 6}, 'questions': out}
    json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'spotters')
