#!/usr/bin/env python3
"""Writes the spine module test into site/tests.json (other tests in the file are kept).
The test's spotters (scan questions) are listed here. Its MCQs and clinical questions are not: they live in site/mcq.json,
tagged "m": "spine" (clinical ones also have "set": "clinical"), and test.html adds them when the test starts.
Each sitting draws `draw` questions at random from the three pools.
Run from the repo root:  python3 tools/test_builder/build_spine.py   then   python3 tools/test_builder/sheet.py spine OUTDIR   (pictures of every spotter to check by eye)
There are no spine test scans (ids ending _t) yet, so the spotters use the teaching scans on slices, planes, sides or levels the lessons
and the baseline test do not open. When test scans arrive, point these at them, choose new slices, re-check every picture and raise `version`.
"Which sequence is this?" questions have no arrow or outline (mark 'none'); their key only has to be a structure on the slice."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vol, qtools
CC, LC, MR = 'Cervical spine on CT', 'Lumbosacral spine on CT', 'Cord, roots and MRI'
C = dict(case='cspine'); L = dict(case='lspine')
SEQ = ['T1', 'T2', 'STIR', 'CT with bone windows', 'CT myelogram']
def seq(case, phase, s, a, label):
    return dict(case=case, phase=phase, view='sag', s=s, type='level', mark='none', key='spinal_cord', label=label, ask='Which kind of image is this?', opts=SEQ, a=a, region=MR)
Q = [
 # cervical spine CT
 dict(C, view='sag', s=113, win='bone', type='name', zoom=0.6, key='posteriorarch_C1', label='Posterior arch of C1', ask='What is the arrowed piece of bone?',
      opts=['Posterior arch of C1 (atlas)', 'Spinous process of C2', 'Dens of C2', 'Occipital bone', 'Lamina of C3'], region=CC),
 dict(C, view='ax', s=300, win='bone', span=5, type='tap', zoom=0.5, key='dens_C2', label='Dens of C2', ask='Tap the dens (odontoid peg).', region=CC),
 dict(C, view='ax', s=151, win='bone', type='name', zoom=0.45, key='lamina_C6', label='Lamina', ask='What is the arrowed part of the vertebra?',
      opts=['Lamina', 'Pedicle', 'Transverse process', 'Vertebral body', 'Articular pillar'], region=CC),
 dict(C, view='ax', s=124, win='bone', span=5, type='tap', zoom=0.5, key='spinous_C7', label='Spinous process', ask='Tap the spinous process.', region=CC),
 dict(C, view='ax', s=180, win='bone', type='name', zoom=0.45, key='articular_C5_left', label='Articular pillar', ask='What is the arrowed part of the vertebra?',
      opts=['Articular pillar (lateral mass)', 'Vertebral body', 'Spinous process', 'Transverse process', 'Dens'], region=CC),
 dict(C, view='sag', s=91, win='bone', type='name', zoom=0.5, key='facet_C5_C6_left', label='Facet joint', ask='What is the arrowed joint?',
      opts=['Facet (zygapophyseal) joint', 'Uncovertebral joint', 'Intervertebral disc', 'Atlanto-axial joint', 'Costovertebral joint'], region=CC),
 dict(C, view='ax', s=232, win='bone', span=3, type='tap', zoom=0.5, zkey='body_C3', key='tforamen_C3_left', also=['tforamen_C3_right'], label='Transverse foramen', ask='Tap a transverse foramen (the hole for the vertebral artery).', region=CC),
 dict(C, view='sag', s=106, type='level', key='disc_C6_C7', label='C6/C7 disc (counting levels)', ask='Which disc is arrowed?',
      opts=['C3/C4', 'C4/C5', 'C5/C6', 'C6/C7', 'C7/T1'], a=3, region=CC),
 dict(C, view='sag', s=116, win='bone', type='level', key='body_T1', label='T1 vertebral body (counting levels)', ask='Which vertebral body is arrowed?',
      opts=['C5', 'C6', 'C7', 'T1', 'T2'], a=3, region=CC),
 dict(C, view='ax', s=225, win='bone', span=5, type='tap', zoom=0.5, key='canal', also=['spinal_cord'], label='Spinal canal', ask='Tap the spinal canal.', region=CC),
 dict(C, view='cor', s=152, win='bone', type='name', zoom=0.6, key='lateralmass_C1_left', label='Lateral mass of C1', ask='What is the arrowed piece of bone?',
      opts=['Lateral mass of C1 (atlas)', 'Occipital condyle', 'Dens of C2', 'Body of C2', 'Mastoid process'], region=CC),
 # lumbosacral spine CT
 dict(L, view='ax', s=284, win='bone', type='name', zoom=0.5, zkey='body_L2', key='transverse_L2_left', label='Transverse process', ask='What is the arrowed part of the vertebra?',
      opts=['Transverse process', 'Pedicle', 'Lamina', 'Spinous process', 'Twelfth rib'], region=LC),
 dict(L, view='ax', s=300, win='bone', span=5, type='tap', zoom=0.5, key='spinous_L1', label='Spinous process', ask='Tap the spinous process.', region=LC),
 dict(L, view='ax', s=250, win='bone', type='name', zoom=0.5, key='lamina_L3', label='Lamina', ask='What is the arrowed part of the vertebra?',
      opts=['Lamina', 'Pedicle', 'Transverse process', 'Vertebral body', 'Articular process'], region=LC),
 dict(L, view='sag', s=155, win='bone', type='name', zoom=0.5, key='foramen_L3_L4_left', label='Neural foramen', ask='What is the arrowed opening?',
      opts=['Neural (intervertebral) foramen', 'Vertebral (spinal) canal', 'Facet joint', 'Sacral foramen', 'Greater sciatic foramen'], region=LC),
 dict(L, view='cor', s=121, win='bone', type='name', zoom=0.6, key='pedicle_L2_right', label='Pedicle', ask='What is the arrowed part of the vertebra?',
      opts=['Pedicle', 'Transverse process', 'Spinous process', 'Lamina', 'Twelfth rib'], region=LC),
 dict(L, view='sag', s=176, win='bone', type='level', key='body_L2', label='L2 vertebral body (counting levels)', ask='Which vertebral body is arrowed?',
      opts=['T12', 'L1', 'L2', 'L3', 'L4'], a=2, region=LC),
 dict(L, view='ax', s=205, type='name', key='iliopsoas_right', label='Psoas', ask='What is the arrowed muscle?',
      opts=['Psoas major', 'Quadratus lumborum', 'Erector spinae', 'Rectus abdominis', 'Gluteus medius'], region=LC),
 dict(L, view='ax', s=240, type='name', key='autochthon_left', label='Erector spinae', ask='What is the arrowed muscle group?',
      opts=['Erector spinae (deep back muscles)', 'Psoas major', 'Quadratus lumborum', 'Latissimus dorsi', 'Gluteus maximus'], region=LC),
 dict(L, view='ax', s=262, type='name', zoom=0.5, key='inferior_vena_cava', label='Inferior vena cava', ask='What is the arrowed vessel?',
      opts=['Inferior vena cava', 'Abdominal aorta', 'Right renal vein', 'Superior mesenteric vein', 'Right common iliac artery'], region=LC),
 dict(L, view='ax', s=152, win='bone', span=4, type='tap', zoom=0.5, zkey='body_L5', key='facet_L5_S1_left', also=['facet_L5_S1_right'], label='Facet joint', ask='Tap a facet joint.', region=LC),
 # MRI
 dict(case='cmri', view='sag', s=36, type='name', rows=(0.45, 0.7), key='csf', label='CSF', ask='This is an MRI of the neck. What is the arrowed bright band?',
      opts=['Cerebrospinal fluid', 'Epidural fat', 'Spinal cord', 'Posterior longitudinal ligament', 'Vertebral artery'], region=MR),
 dict(case='cmri', view='sag', s=37, span=3, type='tap', key='vertebrae_C2', label='C2 vertebra', ask='Tap C2 (the axis).', region=MR),
 seq('cmri', 0, 33, 1, 'Recognising T2'),
 seq('cmri2', 2, 68, 2, 'Recognising STIR'),
 dict(case='lmri', phase=3, view='ax', s=250, type='name', zoom=0.45, key='cauda_equina', label='Cauda equina', ask='This is an axial T2 MRI of the lumbar spine. What are the arrowed dark dots?',
      opts=['Nerve roots of the cauda equina', 'Conus medullaris', 'Epidural veins', 'Ligamentum flavum', 'Facet joints'], region=MR),
 dict(case='lmri', phase=1, view='sag', s=103, type='level', key='vertebrae_L3', label='L3 vertebra on MRI (counting levels)', ask='Which vertebra is arrowed?',
      opts=['L1', 'L2', 'L3', 'L4', 'L5'], a=2, region=MR),
 dict(case='lmri', phase=3, view='ax', s=215, span=6, type='tap', key='autochthon_left', also=['autochthon_right'], label='Erector spinae on MRI', ask='Tap the deep back muscles (erector spinae) on either side.', region=MR),
 dict(case='lmri', phase=0, view='sag', s=101, type='level', key='disc_L4_L5', label='L4/L5 disc on MRI (counting levels)', ask='Which disc is arrowed?',
      opts=['L1/L2', 'L2/L3', 'L3/L4', 'L4/L5', 'L5/S1'], a=3, region=MR),
 seq('wspine', 1, 16, 0, 'Recognising T1'),
]
if __name__ == '__main__':
    out = qtools.build(Q, 'ss')
    path = os.path.join(vol.SITE, 'tests.json'); T = json.load(open(path))
    T['spine'] = {'title': 'Spine and cord test', 'version': 1, 'mins': 20,
      'intro': 'Thirty questions on the spine and cord: parts of the vertebrae to find or name on CT, the cord and roots on MRI, questions on anatomy as seen on imaging, and clinical questions on how the cord and spinal targets are outlined. Each sitting draws a fresh set.',
      'wifi': 'The test loads several spine scans (up to about 85 MB in all), so use Wi-Fi if you can.',
      'review': True, 'pool': {'file': 'mcq.json', 'm': 'spine'}, 'draw': {'spot': 12, 'mcq': 12, 'clinical': 6}, 'questions': out}
    json.dump(T, open(path, 'w'), indent=1, ensure_ascii=False); print('wrote', len(out), 'spotters')
