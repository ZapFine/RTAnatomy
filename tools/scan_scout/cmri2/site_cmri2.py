"""Swap cmri2 to the new scan: files, cases.json row, CASES entry in viewer.html, lesson cmri-seq."""
import json, shutil, re, os
SITE='/home/claude/rtanatomy/site/'; OUT='/root/w/out/'
keep=['cmri2_t2_part00.txt','cmri2_t1_part00.txt','cmri2_stir_part00.txt','cmri2_t1c_part00.txt','cmri2_axt2_part00.txt','cmri2_t23d_part00.txt']
for f in keep+['cmri2_seg.b64.txt','cmri2_labels.json']: shutil.copy(OUT+f,SITE+f)
case=json.load(open(OUT+'cmri2_case.json')); case['phases']=[p for p in case['phases'] if p['ct'][0] in keep]; assert len(case['phases'])==6
L=json.load(open(SITE+'cmri2_labels.json'))
for l in L: l['f']=[float(x) for x in l['f']]
json.dump(L,open(SITE+'cmri2_labels.json','w'))
json.dump(case,open(SITE+'cmri2_case.json','w'))
SUB='T2, T1, STIR, contrast, axial T2, 3D T2'
CREDIT=('Scan: Cancer Moonshot Biobank breast cancer collection (CMB-BRCA, patient MSB-01896), a woman with breast cancer; routine cervical spine MRI at 1.5 T from one visit: '
 'sagittal T2, T1 and STIR and fat-suppressed T1 after gadolinium (0.3 to 0.4 mm pixels, 3 mm slices), axial T2 (0.4 mm pixels, 3 mm slices) and a 3D T2 with 1 mm slices, '
 'all placed on one grid of 0.7 × 0.45 × 0.45 mm and cropped to the spine (The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). '
 'Sagittal sequences are sharp in the sagittal view, the axial T2 in the axial view, and the 3D T2 in every view. The spine looks normal apart from a small bright spot on STIR in a spinous process at about T2, which has not been reported.')
OUTL=('Vertebrae, discs and the spinal canal were outlined automatically (TotalSegmentator MRI) on the 3D T2, which is 54 mm wide, so the tips of the transverse processes are not included. '
 'The cord and CSF were split by signal, and the cord outline stops at the top of C1. Teaching approximations: not checked by a radiologist.')
cs=json.load(open(SITE+'cases.json')); rows=cs if isinstance(cs,list) else cs['cases']
r=next(x for x in rows if x['id']=='cmri2'); r['sub']=SUB; r['credit']=CREDIT; r['outlines']=OUTL
raw=open(SITE+'cases.json').read()
# keep the file's own layout: replace the three strings in place
old=json.loads(raw); orow=next(x for x in (old if isinstance(old,list) else old['cases']) if x['id']=='cmri2')
for k,v in [('sub',SUB),('credit',CREDIT),('outlines',OUTL)]:
    o=json.dumps(orow[k]); assert raw.count(o)==1 or k=='sub', k
    i=raw.index('"id": "cmri2"'); j=raw.index(o,i); raw=raw[:j]+json.dumps(v)+raw[j+len(o):]
open(SITE+'cases.json','w').write(raw); json.loads(raw)
v=open(SITE+'viewer.html').read()
a=v.index("    { id: 'cmri2'"); b=v.index("    { id: 'wspine'",a)
q=lambda s: "'"+s.replace("\\","\\\\").replace("'","\\'")+"'"
new=("    { id: 'cmri2', title: 'Cervical spine MRI: sequences', sub: "+q(SUB)+", start: 'spinal_cord', view: 'sag', phaseNames: ['Sag T2', 'Sag T1', 'Sag STIR', 'T1 + contrast', 'Axial T2', '3D T2'], phase: 0,\n"
     "      credit: "+q(CREDIT)+",\n      outlines: "+q(OUTL)+" },\n")
open(SITE+'viewer.html','w').write(v[:a]+new+v[b:])
# lesson
raw=open(SITE+'lessons.json').read(); Ls=json.loads(raw); ls=Ls if isinstance(Ls,list) else Ls['lessons']
le=next(l for l in ls if l['id']=='cmri-seq'); st=le['steps']
le['title']='Cervical MRI: T1, T2, STIR and contrast'
le['intro']='Flip between the sequences of a routine neck MRI on the same slice and learn what each one shows.'
post={"h":"T1 after gadolinium, fat suppressed","text":"**T1 with fat switched off, after gadolinium.** Fat is now dark, so anything that **enhances** stands out as bright. Normal marrow is grey and the cord does not enhance. The **veins** in the epidural space and behind the vertebral bodies enhance: that is normal. This is the sequence for **epidural tumour, leptomeningeal disease and infection**.","phase":3,"view":"sag","at":{"key":"vertebrae_C5"},"show":["vertebrae_C5","spinal_cord"],"notes":[{"arrow":"vertebrae_C5","text":"Marrow: grey"},{"arrow":"spinal_cord","text":"Cord: no enhancement"}]}
ax=st[3]; ax['phase']=4
ax['text']="**Axial T2** shows the canal in cross-section: the cord, the **CSF rim** around it, and the neural foramina either side. The black dots beside the vertebral body are the **vertebral arteries** (flowing blood is dark). Switch the view to **Axial**; the sagittal sequences look blocky in this plane, which is why we also scan axially."
d3={"h":"3D T2: any plane","text":"A **3D T2** is one block of thin slices (1 mm here), so it stays sharp in **every plane**. It is heavily T2 weighted: CSF is very bright and almost everything else is dark, like a myelogram. In this **coronal** view the cord lies in the bright CSF and the **nerve roots** cross it on their way to the foramina. This scan has no **T2\\*** (gradient echo) sequence: that is the axial sequence that shows the **grey matter** butterfly inside the cord.","phase":5,"view":"cor","at":{"key":"spinal_cord"},"show":["spinal_cord","csf"],"notes":[{"arrow":"spinal_cord","text":"Cord"},{"arrow":"csf","text":"CSF: very bright"}]}
last=st[5]
le['steps']=[st[0],st[1],st[2],post,ax,d3,last]
# write back in the file's own style
print(raw[:300]); 
ind=None
open('/root/w/lessons_new.json','w').write(json.dumps(Ls))
