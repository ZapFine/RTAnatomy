import json, sys, shutil, glob
sys.path.insert(0,'/root/w/py'); from notes_pmri import N
S='/home/claude/rtanatomy/site/'
for f in glob.glob('/root/w/out/pmri_*'): shutil.copy(f,S)
CREDIT=("Scan: Prostate-MRI-US-Biopsy collection (patient Prostate-MRI-US-Biopsy-0486), a man aged 50 having a prostate MRI before a targeted biopsy; 3 T MRI from one visit "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0; Natarajan and colleagues, UCLA). Three sequences: a 3D T2 (0.66 mm pixels, 1.5 mm slices, resampled here to 0.75 mm from head to foot), "
 "and from the diffusion scan the ADC map and a calculated b 1400 image (1.6 mm pixels, 3.6 mm slices: blocky, and they cover less). "
 "The field of view is small, as in any prostate MRI: 17 cm across and 8 cm from just below the prostate apex to the lower bladder and seminal vesicles. It does not show the upper rectum, the pelvic nodes or the penile bulb, "
 "and the lowest 9 mm (blurred at the edge of the 3D block) was cut off. The radiologist marked a small biopsy target in the right peripheral zone towards the apex (not outlined); the transition zone is mildly nodular, as is common at this age. This is not a radiology report.")
OUTL=("The whole prostate outline is the one drawn by the collection's radiologist and published with it (CC BY 4.0). We split it into the peripheral zone and the rest (transition and central zones with the anterior stroma) by T2 signal: that split is a draft. "
 "Bladder, rectal lumen, hip bones, femora, coccyx, gluteus maximus, iliopsoas and the external iliac vessels were outlined automatically (TotalSegmentator MRI). "
 "The rectal wall was added by signal, the seminal vesicles were traced by their bright fluid, and the anal canal is a draft drawn as a disc of muscle below the rectum. "
 "Obturator internus, levator ani, the neurovascular bundles, the urethra and the mesorectal fascia are not outlined yet. Teaching approximations: not checked by a radiologist.")
SUB='T2, ADC, DWI · 3 T prostate MRI'
row=dict(id='pmri',title='Prostate MRI',sub=SUB,credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json')); ids=[x['id'] for x in c]
if 'pmri' in ids: c[ids.index('pmri')]=row
else: c.insert(ids.index('mpelvis')+1,row)
open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read()
q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
ent=("    { id: 'pmri', title: 'Prostate MRI', sub: '%s', start: 'prostate_pz_mr', phaseNames: ['T2', 'ADC', 'DWI (b 1400)'], phase: 0,\n      credit: '%s',\n      outlines: '%s' },\n")%(q(SUB),q(CREDIT),q(OUTL))
if "id: 'pmri'," in v:
    a=v.index("    { id: 'pmri',"); b=v.index("    { id: 'brain', title"); v=v[:a]+v[b:]
k=v.index("    { id: 'brain', title"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json'))
s['t']['pmri']='Prostate MRI'; s['s']=[x for x in s['s'] if x[2]!='pmri']+[[l['name'],l['key'],'pmri'] for l in json.load(open(S+'pmri_labels.json'))]
open(S+'search.json','w').write(json.dumps(s))
m=open(S+'modules.json').read()
if '"pmri"' not in m:
    assert m.count('"cases":["mpelvis"]')==2
    m=m.replace('"cases":["mpelvis"]','"cases":["mpelvis","pmri"]'); open(S+'modules.json','w').write(m)
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add)
