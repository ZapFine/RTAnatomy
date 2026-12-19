import json, sys, shutil, glob
sys.path.insert(0,'/root/w/py'); from notes_breast import N
S='/home/claude/rtanatomy/site/'
for f in glob.glob('/root/w/out/breast_*'): shutil.copy(f,S)
CREDIT=("Scan: FDG-PET-CT-Lesions (autoPET) collection, patient PETCT_987c8a1160, a woman aged 47; the diagnostic contrast CT from a whole-body PET-CT, portal venous phase, "
 "1 mm slices every 0.7 mm with 0.82 mm pixels, cropped from C6 to the bases of the lungs and resampled to 1 mm cubes (The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). "
 "The arms are up, as they are for breast radiotherapy, but she is lying flat, not on a breast board. The data provider removed the head, so the scan starts at C6. "
 "Breasts, chest wall, axillae and the root of the neck look normal. The dataset marks one small lesion near the right hip, far outside this crop. "
 "The contrast was injected into the right arm: the veins of the right axilla are very bright and throw a few streaks.")
OUTL=("Outlines were made automatically with TotalSegmentator and have not been checked by a consultant. Each breast outline is the whole breast mound from the skin to the chest wall, "
 "cut off flat at the lower edge of the sternoclavicular joints and split at the midline: a teaching approximation, not a clinical target volume. "
 "Pectoralis minor was drawn by density (the muscle between pectoralis major and the ribs), and pectoralis major was grown upwards by density from the automatic outline: both are drafts, "
 "and the top of each, near the coracoid process and the humerus, is cut short. The internal mammary vessels were traced by density as one outline for artery and veins; they are only a few voxels wide and stop at about the fourth rib on the left. "
 "The pulmonary trunk and arteries were split from the heart outline with a flat cut. The heart is one outline (no chambers and no left anterior descending artery). "
 "The axillary and subclavian veins, the axillary artery, the brachial plexus, subscapularis, teres major, deltoid, the coracoid process as a separate structure, "
 "and the nodal volumes (axillary levels I to IV, interpectoral, internal mammary) are not outlined yet.")
row=dict(id='breast',title='Breast and axilla',sub='Chest wall, axilla, root of neck \u00b7 contrast CT',credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json'))
if not any(x['id']=='breast' for x in c):
    i=[x['id'] for x in c].index('thorax')+1; c.insert(i,row)
else: c[[x['id'] for x in c].index('breast')]=row
open(S+'cases.json','w').write(json.dumps(c,indent=0))
v=open(S+'viewer.html').read()
q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
ent=("    { id: 'breast', title: 'Breast and axilla', sub: 'Chest wall, axilla, root of neck \u00b7 contrast CT', start: 'breast_left',\n      credit: '%s',\n      outlines: '%s' },\n")%(q(CREDIT),q(OUTL))
if "id: 'breast'" in v:
    a=v.index("    { id: 'breast'"); b=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:a]+v[b:]
k=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
s=json.load(open(S+'search.json'))
s['t']['breast']='Breast and axilla'; s['s']=[x for x in s['s'] if x[2]!='breast']+[[l['name'],l['key'],'breast'] for l in json.load(open(S+'breast_labels.json'))]
open(S+'search.json','w').write(json.dumps(s))
m=open(S+'modules.json').read()
old='{"id":"breast","title":"Breast","tag":"Coming soon","colour":"#fda4af","soon":true,"blurb"'
if old in m: m=m.replace(old,old.replace('"soon":true,','"soon":true,"cases":["breast"],')); open(S+'modules.json','w').write(m)
assert 'breast' in [x for mm in json.load(open(S+'modules.json')) for x in mm.get('cases',[])]
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add)
