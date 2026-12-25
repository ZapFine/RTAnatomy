import json,shutil,glob,os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/')
for f in glob.glob('/root/rc/out/rmri_*'): shutil.copy(f,S)
CREDIT=("Scan: Cancer Moonshot Biobank colorectal cancer collection (CMB-CRC, patient MSB-01262), a man (age not given) having a pelvic MRI for rectal cancer; 3 T MRI from one visit (The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0; National Cancer Institute Cancer Moonshot Biobank). "
 "Three T2 series of the same pelvis: axial, sagittal and coronal, each with 0.7 mm pixels and slices about 4 mm apart, 18 cm across. All are shown on one 0.75 mm grid, so each is sharp in its own plane and soft in the other two. Gel was put into the bowel before the scan and is bright. "
 "The tumour is the thick grey tissue all round the wall of the middle third of the rectum, reaching the lower and upper thirds. The organs around it look normal to us. This is not a radiology report.")
OUTL=("Rectum, mesorectum, anal canal, sphincters, prostate, seminal vesicles, penile bulb and ischioanal fossae were drawn by us on every second axial slice and joined between slices. The rectum includes the tumour and is split into thirds at 5 and 10 cm from the anal verge, estimated along the bowel. "
 "The mesorectal fascia is a 2 mm band round the mesorectum outline, placed on the dark line where it can be seen and guessed where it cannot. Levator ani was drawn on coronal slices and moved to the nearest dark line; obturator internus, piriformis and the internal iliac vessels were picked out by signal inside rough regions. "
 "Bladder, sigmoid, bones, external iliac vessels, iliopsoas and gluteus maximus were outlined automatically (TotalSegmentator MRI) and tidied. No tumour or lymph node is outlined. All are drafts for teaching, not contours: not checked by a radiologist.")
SUB='Mesorectum, sphincters · 3 T T2 in three planes'; T='Male pelvis MRI (rectum)'
row=dict(id='rmri',title=T,sub=SUB,credit=CREDIT,outlines=OUTL)
c=[x for x in json.load(open(S+'cases.json')) if x['id']!='rmri']; c.insert([x['id'] for x in c].index('mpelvis')+1,row); open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read(); q=lambda s:s.replace("'","\\'")
if "id: 'rmri'," in v:
    a=v.index("    { id: 'rmri',"); b=v.index("    { id: 'pmri',"); v=v[:a]+v[b:]
k=v.index("    { id: 'pmri',")
v=v[:k]+("    { id: 'rmri', title: '%s', sub: '%s', start: 'rectum_mid', phaseNames: ['Axial T2', 'Sagittal T2', 'Coronal T2'], phase: 0,\n      credit: '%s',\n      outlines: '%s' },\n"%(T,q(SUB),q(CREDIT),q(OUTL)))+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json')); s['t']['rmri']=T; s['s']=[x for x in s['s'] if x[2]!='rmri']+[[l['name'],l['key'],'rmri'] for l in json.load(open(S+'rmri_labels.json'))]; open(S+'search.json','w').write(json.dumps(s))
