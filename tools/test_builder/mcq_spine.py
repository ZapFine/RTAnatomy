#!/usr/bin/env python3
"""Tags the existing spine MCQs in site/mcq.json for the spine module test ("m": "spine", an id, a region and a label),
tidies two weak options, and adds the new spine MCQs (sm..) and clinical questions (sc.., "set": "clinical").
Safe to run twice: questions that already have their id are left alone.
Run from the repo root:  python3 tools/test_builder/mcq_spine.py
Every new question has a "case" so the viewer's Quiz shows it on that scan (questions with no case show on the female pelvis scan).
Clinical questions: each fact was read in the named source on 2026-12-19 (see REVIEW.md); nothing is asked that could not be read."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'mcq.json')
M = json.load(open(P))
CC, LC, MR, CL = 'Cervical spine on CT', 'Lumbosacral spine on CT', 'Cord, roots and MRI', 'Contouring (clinical)'
# existing questions: (case, start of stem) -> (region, label)
TAG = [
 ('wspine', 'On which MRI sequence is CSF bright', MR, 'CSF on T2'),
 ('wspine', 'Normal adult vertebral marrow on T1', MR, 'Normal marrow on T1'),
 ('wspine', 'Which sequence best shows bone marrow oedema', MR, 'STIR for marrow oedema'),
 ('wspine', 'Suspected metastatic spinal cord compression', MR, 'Imaging for suspected cord compression'),
 ('wspine', 'When numbering vertebrae', MR, 'Counting vertebral levels'),
 ('cspine', 'Which artery runs through the transverse foramina', CC, 'Vertebral artery and transverse foramina'),
 ('cspine', 'Which nerve root exits through the C4/5', CC, 'Cervical root numbering'),
 ('cspine', 'Which vertebra is the vertebra prominens', CC, 'Vertebra prominens (C7)'),
 ('cspine', 'The dens articulates', CC, 'Dens and the arch of C1'),
 ('cspine', 'Which feature is unique to C1', CC, 'C1 has no body'),
 ('cspine', 'At about which vertebral level is the cricoid', CC, 'Level of the cricoid'),
 ('lspine', 'Which nerve root exits through the L4/5', LC, 'Lumbar root numbering'),
 ('lspine', 'Lumbar facet joints are orientated', LC, 'Lumbar facet joints'),
 ('lspine', 'Spondylolysis is a defect', LC, 'Pars interarticularis'),
 ('lspine', 'In adults, the lumbar canal below', LC, 'Contents of the lumbar canal'),
 ('lspine', 'The lumbar plexus forms within', LC, 'Lumbar plexus and psoas'),   # already in the gynae pool (gm22), so it stays there and sm16 is unused
 ('cmri', 'Where is the cervical enlargement', MR, 'Cervical enlargement of the cord'),
 ('cmri', 'Compared with the vertebra of the same number', MR, 'Cord segments and vertebral levels'),
 ('cmri', 'On axial T2, what is the first sign of cord compression', MR, 'First sign of cord compression'),
 ('lmri', 'In adults the conus medullaris usually lies at', MR, 'Level of the conus'),
 ('lmri', 'The thecal sac usually ends', MR, 'End of the thecal sac'),
 ('lmri', 'A posterolateral L4/5 disc', MR, 'Disc protrusion and the traversing root'),
 ('lmri2', 'A vertebral body is dark on T1', MR, 'Marrow metastasis on MRI'),
 ('cmri2', 'On which sequence is fatty bone marrow bright', MR, 'Recognising T1'),
 ('cmri2', 'Which sequence best shows the grey matter', MR, 'Grey matter of the cord'),
]
FIX = {  # weak options replaced (the answer does not move)
 'On which MRI sequence is CSF bright': ('None', 'T1 after gadolinium'),
 'Lumbar facet joints are orientated': ('They have no facet joints', 'In the coronal plane, facing forwards'),
}
def q(i, case, key, region, label, stem, opts, a, explain, clinical=False):
    o = {'key': key, 'stem': stem, 'opts': opts, 'a': a, 'explain': explain, 'case': case}
    if clinical: o['set'] = 'clinical'
    o.update(id=i, m='spine', region=region, label=label); return o
NEW = [
 q('sm26', 'cspine', 'foramen_C7_T1_right', CC, 'The C8 root', 'Through which neural foramen does the C8 nerve root leave the spine?',
   ['C6/C7', 'C7/T1', 'T1/T2', 'C8/T1', 'It has no foramen'], 1,
   'There are eight cervical roots but seven cervical vertebrae. C1 to C7 leave above their own vertebra and C8 leaves between C7 and T1. From T1 down, each root leaves below its own vertebra.'),
 q('sm27', 'cspine', 'dens_C2', CC, 'Movement at C1/C2', 'Which movement happens mainly at the joint between C1 and C2?',
   ['Nodding (flexion and extension)', 'Rotation of the head', 'Side bending', 'Forward sliding', 'No movement: it is fused'], 1,
   'The ring of C1 turns around the dens of C2, which gives about half of the rotation of the neck. Nodding happens mainly between the skull and C1.'),
 q('sm28', 'cspine', 'body_C5', CC, 'Uncovertebral joints', 'Uncinate processes and uncovertebral joints are a feature of which part of the spine?',
   ['C1 and C2 only', 'C3 to C7', 'The thoracic spine', 'The lumbar spine', 'The sacrum'], 1,
   'The side edges of the upper surface of each body from C3 to C7 turn up as uncinate processes and meet the body above. On coronal CT they are the small lips at each side of the disc, just in front of the neural foramen.'),
 q('sm29', 'lspine', 'lamina_L4', LC, 'Ligamentum flavum', 'Which ligament joins the laminae of neighbouring vertebrae and lines the back of the spinal canal?',
   ['Anterior longitudinal ligament', 'Posterior longitudinal ligament', 'Ligamentum flavum', 'Supraspinous ligament', 'Transverse ligament of the atlas'], 2,
   'The ligamentum flavum runs from lamina to lamina at the back and sides of the canal. When thickened it narrows the canal from behind. The posterior longitudinal ligament lies at the front of the canal, on the backs of the bodies and discs.'),
 q('sm30', 'lspine', 'canal', LC, 'Posterior longitudinal ligament', 'Where does the posterior longitudinal ligament lie?',
   ['On the front of the vertebral bodies', 'Inside the canal, on the back of the vertebral bodies and discs', 'Between the laminae', 'Along the tips of the spinous processes', 'Between the transverse processes'], 1,
   'It runs inside the canal down the back of the bodies and discs. A disc that bulges backwards, or tumour growing back from a vertebral body, meets it first.'),
 q('sm31', 'lspine', 'body_L4', LC, 'Level of the iliac crests', 'On a coronal image, a line joining the tops of the iliac crests usually crosses the spine at about which level?',
   ['L1', 'L2', 'L4 or the L4/L5 disc', 'S1', 'S2'], 2,
   'The line between the iliac crests usually crosses L4 or the L4/L5 disc. It is a quick check when counting lumbar levels, together with the last rib and the sacrum.'),
 q('sm32', 'lspine', 'pedicle_L4_right', LC, 'The pedicle', 'On an axial CT slice through the upper half of a lumbar vertebral body, which part joins the body to the rest of the bony ring?',
   ['Pedicle', 'Lamina', 'Spinous process', 'Transverse process', 'Pars interarticularis'], 0,
   'The two pedicles are short thick bars that run back from the upper half of the body. The laminae then join them to the spinous process and close the ring. The neural foramen lies below each pedicle.'),
 q('sm33', 'lspine', 'body_T12', LC, 'Telling T12 from L1', 'On CT, which feature best tells T12 from L1?',
   ['T12 has a larger body', 'T12 carries a rib', 'T12 has no spinous process', 'L1 has transverse foramina', 'L1 has no pedicles'], 1,
   'Thoracic vertebrae carry ribs; lumbar vertebrae have transverse processes instead. The lowest vertebra with a rib is usually T12, but short or extra ribs occur, so also count up from the sacrum.'),
 q('sm34', 'lspine', 'sacrum', LC, 'Sacral foramina', 'Through which openings do the anterior branches of the S1 to S4 nerves enter the pelvis?',
   ['The anterior (pelvic) sacral foramina', 'The posterior sacral foramina', 'The greater sciatic foramen', 'The sacral hiatus', 'The L5/S1 neural foramen'], 0,
   'The anterior rami of S1 to S4 leave through the anterior sacral foramina and join the L4 and L5 roots on the front of piriformis to form the sacral plexus. On coronal CT the foramina are paired holes each side of the midline of the sacrum.'),
 q('sm35', 'lspine', 'body_L3', LC, 'Basivertebral vein', 'On axial CT a short channel enters the middle of the back of a vertebral body from the canal. What is it most likely to be?',
   ['A fracture', 'A lytic metastasis', 'The channel of the basivertebral vein, a normal finding', 'A Schmorl node', 'The neural foramen'], 2,
   'The basivertebral veins drain the body through a midline opening in its back wall. It is in the same place at every level, has a smooth edge and is often Y-shaped. A fracture or deposit does not repeat from level to level.'),
 q('sm36', 'lmri', 'disc_L4_L5', MR, 'Discs on T2', 'On sagittal T2, the centre of a healthy lumbar disc in a young adult is:',
   ['Bright, because it holds water', 'Black, like cortical bone', 'The same as fat on every sequence', 'Bright only after gadolinium', 'Invisible'], 0,
   'The nucleus of a healthy disc holds water and is bright on T2. A worn disc dries out, so it turns dark and loses height.'),
 q('sm37', 'lmri', 'thecal_sac', MR, 'Epidural fat on MRI', 'The epidural fat behind the thecal sac is bright on T1 and on T2 without fat suppression. How does it look on STIR?',
   ['Bright', 'Dark', 'The same as CSF', 'It enhances', 'Grey, like the cord'], 1,
   'STIR switches off the signal from fat, so epidural fat and fatty marrow turn dark while fluid stays bright. That is why oedema and tumour stand out on STIR.'),
 # clinical: how the cord, nerves and spinal targets are outlined
 q('sc01', 'cmri', 'spinal_cord', CL, 'Cord outline: true cord (Mir 2020)', 'In the Global Harmonization Group organ at risk guideline (Mir 2020), what is outlined as the structure "SpinalCord"?',
   ['The true spinal cord', 'The whole bony spinal canal', 'The thecal sac', 'The cord plus a 5 mm margin', 'The vertebral bodies'], 0,
   'Mir 2020 (Global Harmonization Group consensus) outlines the true cord as SpinalCord and has a separate structure, SpinalCanal, for the bony canal. Say which one your dose limit refers to. Needs consultant check.', True),
 q('sc02', 'cspine', 'dens_C2', CL, 'Where brainstem becomes cord (Mir 2020)', 'In the same guideline (Mir 2020), at which landmark does the brainstem outline stop and the spinal cord outline start?',
   ['The top of the posterior clinoid', 'The tip of the dens of C2', 'The lower border of the body of C2', 'The C3/C4 disc', 'The lower edge of the pons'], 1,
   'Mir 2020 (Global Harmonization Group) puts the lower border of the brainstem and the upper border of the spinal cord at the tip of the dens. Some other atlases use the foramen magnum, so check your trial protocol. Needs consultant check.', True),
 q('sc03', 'lspine', 'canal', CL, 'Spinal canal outline (Mir 2020)', 'How is the structure "SpinalCanal" outlined in the Global Harmonization Group guideline (Mir 2020)?',
   ['The inner edge of the bony canal, on bone windows', 'The cord as seen on T2 MRI', 'The cord plus 3 mm', 'The outer edge of the vertebra', 'The CSF only'], 0,
   'Mir 2020 outlines the inner limit of the bony canal on bone windows, from the tip of the dens down to the lowest slice where the canal is seen, usually L5/S1. It is larger than the true cord. Needs consultant check.', True),
 q('sc04', 'lmri', 'cauda_equina', CL, 'Cauda equina outline (Mir 2020)', 'In the Global Harmonization Group guideline (Mir 2020), what is outlined as the cauda equina?',
   ['Each nerve root, one by one', 'The thecal sac from the lower end of the cord to the end of the sac', 'The whole bony canal from T10 to the coccyx', 'The conus only', 'The sacral foramina'], 1,
   'Mir 2020 outlines the thecal sac, which is best seen on MRI. It starts where the cord ends, usually at L1 to L2, and stops where the sac ends, usually at the bottom of S1 but often as low as S2 or beyond. Needs consultant check.', True),
 q('sc05', 'cspine', 'anterior_scalene_right', CL, 'Brachial plexus: between the scalenes (Mir 2020)', 'When outlining the brachial plexus (Mir 2020, following the Hall 2008 atlas), the plexus is followed in the gap between which two muscles?',
   ['Sternocleidomastoid and trapezius', 'Anterior and middle scalene', 'Middle and posterior scalene', 'Longus colli and anterior scalene', 'Levator scapulae and trapezius'], 1,
   'The roots leave their foramina and pass between the anterior and middle scalene muscles, then join the subclavian vessels. Mir 2020 (Global Harmonization Group) outlines this gap and ends the outline at the inner edge of the second rib. Needs consultant check.', True),
 q('sc06', 'cspine', 'foramen_C4_C5_right', CL, 'Brachial plexus: roots (Mir 2020)', 'The brachial plexus outline in Mir 2020 starts at the neural foramina of which nerve roots?',
   ['C3 to C7', 'C4 to C8', 'C5 to T1', 'C6 to T2', 'C7 to T3'], 2,
   'Mir 2020 (Global Harmonization Group) starts at the foramina of the C5, C6, C7, C8 and T1 roots. These are the foramina from C4/C5 down to T1/T2, because C5 leaves above its vertebra and T1 below its vertebra. Needs consultant check.', True),
 q('sc07', 'lspine', 'body_L3', CL, 'Spine SABR: what the CTV adds (Cox 2012)', 'For stereotactic radiotherapy to a spinal metastasis in an unoperated spine, what does the CTV include beyond the visible tumour in the International Spine Radiosurgery Consortium guideline (Cox 2012)?',
   ['A fixed 2 cm margin in every direction', 'One whole vertebra above and one below', 'Marrow with abnormal signal, and neighbouring normal bone at risk of spread', 'The whole spinal canal at that level', 'The paraspinal muscles'], 2,
   'Cox 2012 (International Spine Radiosurgery Consortium) includes marrow with abnormal signal that may hold tumour, plus an expansion into neighbouring normal bone for spread within the marrow space. The CTV follows the parts of the vertebra, not a fixed distance. Needs consultant check.', True),
 q('sc08', 'lspine', 'spinous_L3', CL, 'Spine SABR: ring-shaped CTV (Cox 2012)', 'In the Cox 2012 guideline, when may the CTV form a full ring around the cord?',
   ['Always', 'Whenever the vertebral body is involved', 'Only when the body, both pedicles or laminae and the spinous process are all involved, or epidural disease runs right round the canal', 'Whenever one pedicle is involved', 'Never'], 2,
   'Cox 2012 (International Spine Radiosurgery Consortium) keeps a CTV that encircles the cord for tumour in the body, both pedicles or laminae and the spinous process together, or for extensive disease around the whole epidural space. Otherwise uninvolved parts of the ring are left out. Needs consultant check.', True),
 q('sc09', 'lmri', 'thecal_sac', CL, 'Spine SABR: epidural space (Cox 2012)', 'A metastasis lies in a vertebral body with no epidural disease. In the Cox 2012 guideline, how far is the CTV expanded into the epidural space?',
   ['Not at all', '2 mm', '5 mm', 'To the edge of the cord', 'Around the whole thecal sac'], 0,
   'Cox 2012 (International Spine Radiosurgery Consortium) recommends no epidural expansion of the CTV unless there is epidural disease. Needs consultant check.', True),
 q('sc10', 'lspine', 'pedicle_L3_left', CL, 'Six sectors of a vertebra (Redmond 2017)', 'Spine SABR contouring guidelines divide each vertebra into six sectors (the International Spine Radiosurgery Consortium system, as used in Redmond 2017). Which of these is one sector?',
   ['The transverse process and lamina of one side together', 'The disc', 'The front half of the body', 'Both pedicles together', 'The facet joint alone'], 0,
   'The six sectors are the body, the left pedicle, the left transverse process with lamina, the spinous process, the right transverse process with lamina, and the right pedicle (Redmond 2017, using the system of Cox 2012). The CTV is built from whole sectors. Needs consultant check.', True),
 q('sc11', 'lspine', 'lamina_L3', CL, 'Spine SABR after surgery (Redmond 2017)', 'A patient has had decompression and fixation for a spinal metastasis and is planned for postoperative stereotactic radiotherapy. In the consensus guideline (Redmond 2017), which extent of disease defines the CTV?',
   ['Only tumour still seen after surgery', 'The whole extent of bone and epidural disease before surgery, plus the neighbouring parts of the vertebra', 'The metalwork and the scar', 'The vertebra above and below', 'The whole surgical field including the skin'], 1,
   'Redmond 2017 treats the whole preoperative extent of bone and epidural disease with the adjoining bony compartments at risk. The metalwork is left out of the CTV. A ring-shaped CTV is used when epidural disease went right round the canal before surgery. Needs consultant check.', True),
 q('sc12', 'wspine', 'vertebrae_T8', CL, 'MRI for suspected cord compression (NICE 2023)', 'Which set of MRI images does NICE guideline NG234 (2023) ask for in suspected spinal metastases or cord compression?',
   ['Axial T2 of the painful level only', 'Sagittal T1 and/or STIR of the whole spine, sagittal T2, and axial images through any abnormality', 'Coronal STIR of the lumbar spine', 'Sagittal T2 of the cervical spine only', 'Diffusion-weighted images only'], 1,
   'NICE NG234 (2023): sagittal T1 and/or STIR of the whole spine finds the metastases, sagittal T2 shows the level and degree of compression, and axial images go through anything abnormal. The whole spine is imaged because compression at more than one level is seen in up to a third of patients (RCR Radiotherapy dose fractionation, fourth edition). Needs consultant check.', True),
]
done = {x.get('id') for x in M}; n = 0
for case, start, region, label in TAG:
    hit = [x for x in M if x.get('case') == case and x['stem'].startswith(start)]
    assert len(hit) == 1, (case, start, len(hit)); x = hit[0]
    if start in FIX and FIX[start][0] in x['opts']: x['opts'][x['opts'].index(FIX[start][0])] = FIX[start][1]
    if not x.get('id'): n += 1; x.update(id='sm%02d' % (TAG.index((case, start, region, label)) + 1), m='spine', region=region, label=label)
add = [x for x in NEW if x['id'] not in done]; M += add
json.dump(M, open(P, 'w'), indent=0, ensure_ascii=False)
print('tagged', n, 'added', len(add), '| spine pool:', sum(1 for x in M if x.get('m') == 'spine' and not x.get('set')), 'MCQs,', sum(1 for x in M if x.get('m') == 'spine' and x.get('set')), 'clinical')
