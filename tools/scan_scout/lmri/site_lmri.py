"""Site entries for the new lmri (MSB-05756) and for the old scan, kept as lmri2 for the sequences-and-metastasis lesson."""
import json, re
S='/home/claude/rtanatomy/site/'
J=lambda n: json.load(open(S+n))
def W(n,d,**k): json.dump(d,open(S+n,'w'),ensure_ascii=False,**k)
CREDIT="Scan: Cancer Moonshot Biobank lung cancer collection (CMB-LCA, patient MSB-05756), an adult with lung cancer; routine lumbar spine MRI at 1.5 T from one visit: sagittal T2, T1 and fat-suppressed T2 (0.3 to 0.4 mm pixels, 4 mm slices every 5 mm) and axial T2 in two tilted blocks from the sacrum to L1 (0.45 mm pixels, 4 mm slices every 5 mm), all placed on one grid of 0.75 × 0.55 × 0.6 mm and cropped to the spine and its muscles (The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). Sagittal sequences are sharp in the sagittal view and cover the middle 80 mm; the axial T2 is sharp in the axial view. We saw no vertebral deposit. The discs are dark (dried out) and the canal looks a little narrow at L4/5. This is not a radiology report."
OUTL="Vertebrae, discs, sacrum, muscles, vessels and kidneys were outlined automatically (TotalSegmentator MRI): on the axial T2 from the sacrum to L1, and on the sagittal T2 above that, where the outlines are only 80 mm wide. The CSF, cord, conus and nerve roots were split by signal (CSF is bright on T2 and dark on T1). The conus tip was placed behind the upper part of L1 from the sagittal images, and the root outline catches only the darkest roots. Vertebrae were numbered automatically; no ribs are in the picture to confirm the count. Teaching approximations: not checked by a radiologist."
SUB='T2, T1, fat-sat T2 · axial T2'; PN=['Sag T2','Sag T1','Sag T2 fat-sat','Axial T2']
T2='Lumbar spine MRI: sequences'; SUB2='L1 metastasis · T2, T1, STIR, contrast'
# cases.json
c=J('cases.json'); i=[r['id'] for r in c].index('lmri'); old=dict(c[i])
if 'lmri2' not in [r['id'] for r in c]:
    c[i]=dict(old,sub=SUB,credit=CREDIT,outlines=OUTL)
    c.insert([r['id'] for r in c].index('cmri2')+1, dict(old,id='lmri2',title=T2,sub=SUB2))
    json.dump(c,open(S+'cases.json','w'),ensure_ascii=True,indent=0)
# viewer.html CASES
v=open(S+'viewer.html').read()
if "id: 'lmri2'" not in v:
    m=re.search(r"    \{ id: 'lmri', .*?\n      credit: .*?\n      outlines: .*? \},\n",v); blk=m.group(0)
    q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
    new=("    { id: 'lmri', title: 'Lumbar spine MRI', sub: '%s', start: 'conus', view: 'sag', phaseNames: %s, phase: 0,\n      credit: '%s',\n      outlines: '%s' },\n")%(SUB,json.dumps(PN).replace('"',"'"),q(CREDIT),q(OUTL))
    b2=blk.replace("id: 'lmri', title: 'Lumbar spine MRI', sub: 'T2, T1, STIR, contrast, axials', start: 'conus'","id: 'lmri2', title: '%s', sub: '%s', start: 'lesion_L1'"%(T2,SUB2)); assert b2!=blk
    v=v.replace(blk,new)
    m2=re.search(r"    \{ id: 'cmri2', .*?\n      credit: .*?\n      outlines: .*? \},\n",v); v=v.replace(m2.group(0),m2.group(0)+b2)
    open(S+'viewer.html','w').write(v)
# search.json
s=J('search.json')
if 'lmri2' not in s['t']:
    t={}
    for k,val in s['t'].items():
        t[k]=val
        if k=='cmri2': t['lmri2']=T2
    s['t']=t; olds=[e for e in s['s'] if e[2]=='lmri']; news=[[l['name'],l['key'],'lmri'] for l in J('lmri_labels.json')]
    out=[]; done=False
    for e in s['s']:
        if e[2]=='lmri':
            if not done: out+=news; done=True
            continue
        out.append(e)
    out+=[[a,b,'lmri2'] for a,b,_ in olds]; s['s']=out; W('search.json',s)
# modules.json
m=J('modules.json'); raw=open(S+'modules.json').read()
if '"lmri2"' not in raw:
    raw2=raw.replace('"cases":["cspine","lspine","cmri","cmri2","lmri","wspine"]','"cases":["cspine","lspine","cmri","cmri2","lmri","lmri2","wspine"]'); assert raw2!=raw; open(S+'modules.json','w').write(raw2)
# mcq.json: the metastasis question goes with the old scan
raw=open(S+'mcq.json').read(); q=J('mcq.json'); n=0
for x in q:
    if x.get('case')=='lmri' and x.get('key')=='lesion_L1': n+=1
assert n<=1
raw2=re.sub(r'("key": "lesion_L1",\s*"case": )"lmri"',r'\1"lmri2"',raw)
if raw2!=raw: open(S+'mcq.json','w').write(raw2)
# notes.json: the conus note named the old scan's level
raw=open(S+'notes.json').read(); raw2=raw.replace('usually at L1 to L2 in adults (here at about the top of L2).','usually at L1 to L2 in adults.')
if raw2!=raw: open(S+'notes.json','w').write(raw2)
# lessons.json
raw=open(S+'lessons.json').read(); Ls=json.loads(raw)
seq=[l for l in Ls if l['id']=='lmri-seq'][0]; det=[l for l in Ls if l['id']=='lmri-detail'][0]
seq['case']='lmri2'
det['intro']='The conus, cauda equina, thecal sac and discs on a sagittal and axial T2 of the lumbar spine.'; det['phase']=0
st=det['steps']
st[0].update(h='Sagittal T2',text='A **sagittal T2** of the lumbar spine. Bright **CSF** fills the **thecal sac**; the **cord** comes down from above and ends at the **conus**. Count up from the **sacrum**: L5, L4, L3, L2, L1, T12.',phase=0)
st[1].update(text='The cord tapers to the **conus**, usually at **L1 to L2** (here behind the upper part of L1). A conus below L2 to L3 in an adult suggests a **tethered cord**.',phase=0)
st[2].update(text='Below the conus the sac holds the **cauda equina**: the lumbar and sacral roots, dark threads in bright CSF. Lying supine they settle **towards the back** of the sac. This is the **axial T2** at about L2: the roots are a cluster of dark dots.',phase=3,atz=345); st[2].pop('at',None)
st[3].update(phase=0)
st[4].update(text='A healthy young disc is **bright in the middle** on T2. Here the discs are **dark**: they dry out with age. A **posterolateral** disc bulge at L4/5 usually presses on the **traversing L5 root** in the lateral recess; a **far lateral** one hits the **exiting L4 root** in the foramen.',phase=0)
st[5].update(text='On the **axial T2** at L3: **psoas** lies beside the body (lumbar plexus inside it); the **deep back muscles** (multifidus, erector spinae) lie behind. The **aorta** and **IVC** lie in front of the body.',phase=3,atz=285); st[5].pop('at',None)
open(S+'lessons.json','w').write(json.dumps(Ls,ensure_ascii=True,indent=0))
print('ok')
