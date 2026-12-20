import json, sys, shutil, glob
sys.path.insert(0,'/root/w/py'); from notes_brain import N, EXTRA
S='/home/claude/rtanatomy/site/'
for f in glob.glob('/root/w/out/brain_*'): shutil.copy(f,S)
CREDIT=("Scan: CPTAC lung adenocarcinoma collection (CPTAC-LUAD, patient C3L-01330), a woman aged 68 with lung adenocarcinoma; staging brain MRI at 1.5 T from one visit "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). Four sequences: T1 before contrast, T2 and FLAIR (axial 2D, 5 mm slices; T1 and T2 every 7.5 mm, FLAIR every 5 mm) "
 "and a 3D T1 gradient echo after gadolinium (0.5 mm pixels, 1 mm slices). The 2D sequences were lined up with the 3D T1 (she moved up to 3 mm between sequences) and all four were put on one grid of 0.8 mm cubes. "
 "The T1 + contrast is sharp in every view; T1, T2 and FLAIR are sharp only in the axial view, look blocky in the other two, and stop just short of the top of the head and of the skull base. "
 "To protect her identity we removed the face in front of and below the eyes (nose, cheeks, mouth and jaw); the eyes, forehead and ears remain. "
 "We see no metastasis, and the brain looks normal for her age (mild shrinkage and a few small bright spots in the white matter on FLAIR), but no radiologist has reported it for this site.")
OUTL=("Brainstem, cerebellum, hippocampi, amygdalae, thalami, caudate, putamen, globus pallidus and the ventricles were outlined automatically with FastSurfer on the 3D T1 + contrast; "
 "the pituitary, its stalk, the hypothalamus, mammillary bodies, fornix, pineal and the back of the optic tracts with FastSurfer's HypVINN. "
 "HypVINN missed the optic chiasm and the right optic nerve on this scan, so both optic nerves, the chiasm and the front of the tracts were drawn by tracing a path through nerve-like signal between points placed by eye. "
 "The eyes and lenses were drawn by signal and the corpus callosum by geometry (the midline white matter only). "
 "The software's split of the cortex into lobes failed on this contrast scan (grey and white matter look too alike), so the lobes are not outlined; nor are the cochleae, which need a thin T2 or CT. "
 "All are teaching approximations and have not been checked by a radiologist.")
SUB='T1, T1 + contrast, T2, FLAIR'
row=dict(id='brain',title='Brain MRI',sub=SUB,credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json')); ids=[x['id'] for x in c]
if 'brain' in ids: c[ids.index('brain')]=row
else: c.insert(ids.index('breast')+1,row)
open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read()
q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
ent=("    { id: 'brain', title: 'Brain MRI', sub: '%s', start: 'brainstem', view: 'sag', phaseNames: ['T1', 'T1 + contrast', 'T2', 'FLAIR'], phase: 1,\n      credit: '%s',\n      outlines: '%s' },\n")%(q(SUB),q(CREDIT),q(OUTL))
if "id: 'brain'," in v:
    a=v.index("    { id: 'brain',"); b=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:a]+v[b:]
k=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json'))
s['t']['brain']='Brain MRI'; s['s']=[x for x in s['s'] if x[2]!='brain']+[[l['name'],l['key'],'brain'] for l in json.load(open(S+'brain_labels.json'))]
open(S+'search.json','w').write(json.dumps(s))
m=open(S+'modules.json').read()
old='{"id":"brain","title":"Brain and CNS","tag":"Coming soon","colour":"#c4b5fd","soon":true,"blurb"'
assert old in m or '"cases":["brain"]' in m
m=m.replace(old,old.replace('"soon":true,','"soon":true,"cases":["brain"],')); open(S+'modules.json','w').write(m)
assert 'brain' in [x for mm in json.load(open(S+'modules.json')) for x in mm.get('cases',[])]
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
ext=[]
for k,d in EXTRA.items():
    for f,t in d.items():
        if f not in n[k]: n[k][f]=t; ext.append(k+'.'+f)
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add,'fields added',ext)
