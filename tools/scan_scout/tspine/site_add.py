"""Site entries for tspine: files, case row, viewer entry, search, spine module, notes, lesson tspine-detail."""
import json, re, shutil
S = '/home/claude/rtanatomy/site/'; OUT = '/root/w/out/'
J = lambda n: json.load(open(S + n))
for f in ['tspine_case.json', 'tspine_labels.json', 'tspine_seg.b64.txt', 'tspine_ct_part00.txt', 'tspine_ct_part01.txt']: shutil.copy(OUT + f, S + f)
TITLE = 'Thoracic spine'; SUB = 'CT · vertebrae, rib joints, muscles'
CREDIT = ("Scan: FDG-PET-CT-Lesions (autoPET) collection, patient PETCT_ea6c621616, a man aged 30; the diagnostic contrast CT from a whole-body PET-CT, portal venous phase, "
          "1 mm slices every 0.7 mm with 0.84 mm pixels, cropped from C7 to L1 and about 19 cm wide, resampled to 0.84 mm cubes (The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). "
          "Soft-tissue reconstruction, so bone edges are a little softer than on a bone reconstruction, but the spine is straight and young with no degenerative change. "
          "Taken with the arms down. The dataset marks one small area of disease in the left lower lobe of the lung, outside this crop.")
OUTL = ("Vertebrae, ribs, cord, muscles, lungs and great vessels were outlined automatically (TotalSegmentator). The software stopped most ribs short of the spine, so each rib was grown towards the vertebra through bone by density. "
        "Each vertebra was then split into body, pedicles, laminae, spinous, transverse and articular processes by geometry around the canal, and the facet joints, discs, neural foramina, costovertebral joints (rib head) and costotransverse joints (rib tubercle) were drawn by geometry where two bones meet. "
        "The joints are drawn as the thin layer where the bones touch, and the split between lamina and articular processes is rough. The 'spinal cord and thecal sac' outline is the whole contents of the dural sac: on CT the cord and the CSF around it look the same. "
        "All are teaching approximations and have not been checked by a radiologist.")
c = J('cases.json')
if 'tspine' not in [r['id'] for r in c]:
    i = [r['id'] for r in c].index('cspine') + 1
    c.insert(i, dict(id='tspine', title=TITLE, sub=SUB, credit=CREDIT, outlines=OUTL))
    json.dump(c, open(S + 'cases.json', 'w'), ensure_ascii=True, indent=0)
v = open(S + 'viewer.html').read()
if "id: 'tspine'" not in v:
    q = lambda s: s.replace("\\", "\\\\").replace("'", "\\'")
    new = ("    { id: 'tspine', title: '%s', sub: '%s', start: 'body_T6', view: 'ax', win: 'bone',\n      credit: '%s',\n      outlines: '%s' },\n") % (TITLE, SUB, q(CREDIT), q(OUTL))
    m = re.search(r"    \{ id: 'lspine', ", v); v = v[:m.start()] + new + v[m.start():]
    open(S + 'viewer.html', 'w').write(v)
s = J('search.json')
if 'tspine' not in s['t']:
    t = {}
    for k, val in s['t'].items():
        t[k] = val
        if k == 'cspine': t['tspine'] = TITLE
    s['t'] = t
    s['s'] += [[l['name'], l['key'], 'tspine'] for l in J('tspine_labels.json')]
    json.dump(s, open(S + 'search.json', 'w'), ensure_ascii=False)
raw = open(S + 'modules.json').read()
if '"tspine"' not in raw:
    raw2 = raw.replace('"cases":["cspine","lspine",', '"cases":["cspine","tspine","lspine",', 1); assert raw2 != raw
    raw2 = raw2.replace('"lessons":["cspine-detail","lspine-detail",', '"lessons":["cspine-detail","tspine-detail","lspine-detail",', 1); assert '"tspine-detail"' in raw2
    open(S + 'modules.json', 'w').write(raw2)
N = J('notes.json')
N.setdefault('costovertebral', {
    "what": "The costovertebral joint: the synovial joint between the head of a rib and the side of the vertebral bodies.",
    "identify": "On an axial slice at the level of a disc, the rib head sits against the back of the side of the bodies, just in front of the neural foramen and the transverse process. Ribs 2 to 9 meet two vertebrae (the vertebra of the same number and the one above) and the disc between them; ribs 1, 10, 11 and 12 usually meet one vertebra only.",
    "confuse": "The costotransverse joint, further back and out, where the tubercle of the rib meets the transverse process; and the facet joint, which is behind the foramen.",
    "relations": "Behind and above it: the neural foramen and the exiting intercostal nerve. In front: the sympathetic trunk runs down over the rib heads. The azygos vein (right), hemiazygos vein and aorta (left) lie in front and to the side.",
    "rt": "Metastases in the back of a vertebral body or a rib head can grow through the foramen into the epidural space (a paraspinal mass). When you treat a thoracic vertebra, check the rib heads and foramina on both sides so the target covers any spread there."})
N.setdefault('costotransverse', {
    "what": "The costotransverse joint: the synovial joint between the tubercle of a rib and the transverse process of the vertebra of the same number (ribs 1 to 10).",
    "identify": "Follow the rib back from the costovertebral joint along its neck: the tubercle rests on the front of the tip of the transverse process.",
    "confuse": "The costovertebral joint (further forward, against the body) and the facet joint (closer to the midline, between the articular processes).",
    "relations": "The deep back muscles lie behind it; the neck of the rib joins it to the rib head; the intercostal nerve and vessels run below the rib.",
    "rt": "Ribs 11 and 12 have no costotransverse joint. With the rib count (rib 1 on T1, rib 12 on T12), this helps you be sure of the vertebral level before you set a field edge."})
json.dump(N, open(S + 'notes.json', 'w'), ensure_ascii=False, indent=0)
L = J('lessons.json')
if 'tspine-detail' not in [l['id'] for l in L]:
    st = [
     dict(h='A typical thoracic vertebra', text='This is **T6** on the **bone window**. The **body** is heart-shaped and the **canal** is small and round. The **pedicles** are short, the **transverse processes** point backwards and outwards, and the **spinous process** is long and slopes down.',
          view='ax', at={'key': 'body_T6'}, win='bone', show=['body_T6', 'pedicle_T6_right', 'pedicle_T6_left', 'lamina_T6', 'spinous_T6', 'transverse_T6_right', 'transverse_T6_left', 'canal'],
          notes=[{'arrow': 'body_T6', 'text': 'Body'}, {'arrow': 'pedicle_T6_left', 'text': 'Pedicle'}, {'arrow': 'transverse_T6_right', 'text': 'Transverse process'}, {'arrow': 'spinous_T6', 'text': 'Spinous process'}]),
     dict(h='Ribs give the level', text='Every thoracic vertebra carries a pair of ribs. **Rib 1** joins **T1** and **rib 12** joins **T12**, so you can number a thoracic vertebra by following its rib. Count from both ends if the level matters: a cervical rib or a short twelfth rib throws the count out.',
          view='cor', at={'key': 'costovertebral_T6_right'}, win='bone', show=['rib_right_6', 'rib_left_6', 'body_T6', 'rib_right_1', 'rib_left_1'],
          notes=[{'arrow': 'rib_right_6', 'text': 'Rib 6'}, {'arrow': 'body_T6', 'text': 'T6'}],
          task={'tap': 'rib_left_6', 'ask': 'Tap the left sixth rib.', 'ok': 'Yes: it runs to T6.', 'no': "Patient's left is on the right of the screen."}),
     dict(h='Two joints for each rib', text='The **head** of the rib meets the side of the bodies at the **costovertebral joint**: ribs 2 to 9 sit across the disc and touch the vertebra above as well. Further out, the **tubercle** rests on the **transverse process** at the **costotransverse joint** (ribs 1 to 10 only).',
          view='ax', at={'key': 'costovertebral_T7_right'}, win='bone', show=['costovertebral_T7_right', 'costovertebral_T7_left', 'costotransverse_T7_right', 'costotransverse_T7_left', 'rib_right_7', 'rib_left_7', 'transverse_T7_right', 'transverse_T7_left'],
          notes=[{'arrow': 'costovertebral_T7_right', 'text': 'Costovertebral joint'}, {'arrow': 'costotransverse_T7_left', 'text': 'Costotransverse joint'}],
          task={'tap': 'costotransverse_T7_left', 'ask': 'Tap the left costotransverse joint.', 'ok': 'Correct: rib tubercle on the transverse process.', 'no': 'Look further back and out, where the rib meets the transverse process.'}),
     dict(h='Spinous processes slope down', text='On the **sagittal** view the mid-thoracic spinous processes overlap like roof tiles. The tip of each one lies at about the level of the **body below**, so a skin mark on a spinous process sits lower than its own vertebral body.',
          view='sag', at={'key': 'spinous_T7'}, win='bone', show=['spinous_T6', 'spinous_T7', 'body_T6', 'body_T7', 'body_T8'],
          notes=[{'arrow': 'spinous_T7', 'text': 'T7 spinous process'}, {'arrow': 'body_T8', 'text': 'T8 body'}]),
     dict(h='Facet joints face backwards', text='Thoracic facet joints lie close to the **coronal plane**: the superior articular facets face backwards. This allows rotation but limits bending forwards and backwards, helped by the rib cage. **T12** is a transitional vertebra: its lower facets are lumbar-type.',
          view='ax', at={'key': 'facet_T6_T7_right'}, win='bone', show=['facet_T6_T7_right', 'facet_T6_T7_left', 'articular_T6_right', 'articular_T7_right', 'articular_T6_left', 'articular_T7_left'],
          notes=[{'arrow': 'facet_T6_T7_right', 'text': 'T6/7 facet joint'}]),
     dict(h='Foramina and roots', text='On a **sagittal** slice through the pedicles each foramen lies **below a pedicle**. A thoracic root exits below the pedicle of the vertebra with the same number: the **T6 root** leaves through the **T6/T7 foramen** and runs on under rib 6 as the intercostal nerve. The rib head lies just in front of the foramen.',
          view='sag', at={'key': 'foramen_T6_T7_right'}, win='bone', show=['pedicle_T6_right', 'pedicle_T7_right', 'foramen_T6_T7_right', 'foramen_T5_T6_right', 'foramen_T7_T8_right'],
          notes=[{'arrow': 'foramen_T6_T7_right', 'text': 'T6/7 foramen'}, {'arrow': 'pedicle_T6_right', 'text': 'T6 pedicle'}]),
     dict(h='Cord and neighbours', text='The thoracic canal is the **narrowest** part of the canal, so there is little room around the cord: most metastatic cord compression happens here. The **oesophagus** and **aorta** lie just in front of the bodies and the **deep back muscles** behind. On CT the cord and the CSF look the same, so the outline is the whole thecal sac.',
          view='ax', at={'key': 'body_T8'}, win='soft', show=['spinal_cord', 'esophagus', 'aorta', 'autochthon_right', 'autochthon_left'],
          notes=[{'arrow': 'spinal_cord', 'text': 'Thecal sac'}, {'arrow': 'esophagus', 'text': 'Oesophagus'}, {'arrow': 'aorta', 'text': 'Aorta'}]),
    ]
    les = dict(id='tspine-detail', group='Spine in detail', title='Thoracic spine in detail', mins=9, case='tspine',
               intro='The parts of a thoracic vertebra, the rib joints that give the level, facet joints, foramina and the neighbours of the cord, on CT.', steps=st)
    i = [l['id'] for l in L].index('lspine-detail'); L.insert(i, les)
    open(S + 'lessons.json', 'w').write(json.dumps(L, ensure_ascii=True, indent=0))
print('ok')
