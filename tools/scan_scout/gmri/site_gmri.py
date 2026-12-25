import json, sys, shutil, glob
sys.path.insert(0,'/root/w/py'); from notes_gmri import N
S='/home/claude/rtanatomy/site/'
for f in glob.glob('/root/w/out/gmri_*'): shutil.copy(f,S)
CREDIT=("Scan: Cancer Moonshot Biobank colorectal cancer collection (CMB-CRC, patient MSB-06236), a woman (age not given) having a staging pelvic MRI for rectal cancer; 1.5 T MRI from one visit "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0; National Cancer Institute Cancer Moonshot Biobank). Three sequences: a high resolution axial T2 (0.43 mm pixels, 3 mm slices tilted about 19 degrees, as acquired, to lie square to the rectum and cervix), "
 "and from the diffusion scan, taken two minutes later, the ADC map and the b 800 image (1.6 mm pixels, 5.5 mm slices: blocky, and slightly distorted). Everything is shown on one 0.75 mm grid in the frame of the axial T2, so side views are softer than axial ones. "
 "The uterus, cervix, vagina and bladder look normal on this scan; the uterus is anteverted and sharply anteflexed over a fairly empty bladder. The tumour is in the upper and middle rectum (bright on the b 800 image). This is not a radiology report.")
OUTL=("The uterine body, endometrium, cervix and vagina were drawn by us: rough outlines on key slices, joined between slices and trimmed to the tissue darker than fat. "
 "The cervix is cut from the body at the level of the internal os and from the vagina at the level of the external os, so the fornices are counted as cervix, and the lowest part of the vagina is not outlined. These are drafts. "
 "Bladder, rectum, sigmoid, small bowel, bones, external iliac vessels and the iliopsoas and gluteal muscles were outlined automatically (TotalSegmentator MRI) and tidied; the rectum includes the tumour and is cut from the sigmoid at a level. "
 "Ovaries, ureters, urethra, levator ani, obturator internus and the parametria are not outlined yet. Teaching approximations: not checked by a radiologist.")
SUB='T2, ADC, DWI · 1.5 T pelvic MRI'
row=dict(id='gmri',title='Female pelvis MRI',sub=SUB,credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json')); ids=[x['id'] for x in c]
if 'gmri' in ids: c[ids.index('gmri')]=row
else: c.insert(ids.index('gyn')+1,row)
open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read()
q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
ent=("    { id: 'gmri', title: 'Female pelvis MRI', sub: '%s', start: 'cervix_mr', phaseNames: ['T2', 'ADC', 'DWI (b 800)'], phase: 0,\n      credit: '%s',\n      outlines: '%s' },\n")%(q(SUB),q(CREDIT),q(OUTL))
if "id: 'gmri'," in v:
    a=v.index("    { id: 'gmri',"); b=v.index("    { id: 'brain', title"); v=v[:a]+v[b:]
k=v.index("    { id: 'brain', title"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json'))
s['t']['gmri']='Female pelvis MRI'; s['s']=[x for x in s['s'] if x[2]!='gmri']+[[l['name'],l['key'],'gmri'] for l in json.load(open(S+'gmri_labels.json'))]
open(S+'search.json','w').write(json.dumps(s))
m=open(S+'modules.json').read()
if '"gmri"' not in m:
    assert m.count('"cases":["gyn"]}')==1 and m.count('"cases":["mpelvis","pmri"],"blurb":"Mesorectum')==1
    m=m.replace('"cases":["gyn"]}','"cases":["gyn","gmri"]}').replace('"cases":["mpelvis","pmri"],"blurb":"Mesorectum','"cases":["mpelvis","pmri","gmri"],"blurb":"Mesorectum')
    open(S+'modules.json','w').write(m)
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add)
