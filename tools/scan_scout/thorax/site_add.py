import json, sys, shutil, glob
sys.path.insert(0,'/root/w/scripts'); from notes_thorax import N
S='/home/claude/rtanatomy/site/'
for f in glob.glob('/root/w/out/thorax_*'): shutil.copy(f,S)
CREDIT=("Scan: CPTAC-STAD collection (patient C3L-06707), man in his 50s with stomach cancer having a staging CT, with normal-appearing chest anatomy; "
 "contrast CT chest, abdomen and pelvis with 1 mm slices, cropped to the chest from the cricoid cartilage to the bases of the lungs and resampled to 1 mm cubes "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). Taken on a deep breath in with the arms down by the sides, so there are streaks across the shoulders and the root of the neck; "
 "radiotherapy planning scans of the chest are usually taken with the arms up. The contrast was injected into the right arm: the right subclavian vein is very bright and throws streaks. "
 "The same patient's pelvis is the Male pelvis scan.")
OUTL=("Outlines were made automatically with TotalSegmentator and have not been checked by a consultant. The pulmonary trunk and arteries were separated from the heart outline and traced into the hila by density: a draft. "
 "The heart is one outline (no chambers or coronary arteries). The split of the aorta into ascending, arch and descending parts is estimated (a flat cut at the level where the arch closes), "
 "and the split of the airway into trachea and main bronchi is a flat cut at the carina; each bronchus outline is the air inside it and runs on into the lobar bronchi at the hilum. "
 "The lobes of the lungs are divided along the fissures as the software found them. The azygos vein, subclavian and axillary veins, the brachial plexus, the diaphragm, the chest wall muscles, "
 "the mediastinal nodal stations and the supraclavicular fossa are not outlined yet.")
row=dict(id='thorax',title='Thorax',sub='Lungs and mediastinum \u00b7 contrast CT',credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json'))
if not any(x['id']=='thorax' for x in c):
    i=[x['id'] for x in c].index('headneck')+1; c.insert(i,row)
else: c[[x['id'] for x in c].index('thorax')]=row
open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read()
q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
ent=("    { id: 'thorax', title: 'Thorax', sub: 'Lungs and mediastinum \u00b7 contrast CT', start: 'aortic_arch',\n      credit: '%s',\n      outlines: '%s' },\n")%(q(CREDIT),q(OUTL))
if "id: 'thorax'" in v:
    a=v.index("    { id: 'thorax'"); b=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:a]+v[b:]
k=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json'))
s['t']['thorax']='Thorax'; s['s']=[x for x in s['s'] if x[2]!='thorax']+[[l['name'],l['key'],'thorax'] for l in json.load(open(S+'thorax_labels.json'))]
open(S+'search.json','w').write(json.dumps(s))
m=open(S+'modules.json').read()
old='{"id":"thorax","title":"Thorax and lung","tag":"Coming soon","colour":"#facc15","soon":true,"blurb"'
if old in m: m=m.replace(old,old.replace('"soon":true,','"soon":true,"cases":["thorax"],')); open(S+'modules.json','w').write(m)
assert 'thorax' in [x for mm in json.load(open(S+'modules.json')) for x in mm.get('cases',[])]
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add)
