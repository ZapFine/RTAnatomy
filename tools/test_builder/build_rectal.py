#!/usr/bin/env python3
"""Writes the rectal module test into site/tests.json (other tests are kept). Spotters are here; MCQs and clinical questions come from mcq_rectal.py (site/mcq.json, "m": "rectal").
Run from the repo root:  python3 tools/test_builder/build_rectal.py   then   python3 tools/test_builder/sheet.py rectal OUTDIR
No test scan yet: spotters use the teaching scans on slices the lessons do not open. rmri slices are voxels of its 0.75 mm grid (source slices about every 5.3)."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vol,qtools
RE,ME,AN,NO,OA='Rectum','Mesorectum and fascia','Anal canal and pelvic floor','Vessels and nodes','Organs at risk'
A=dict(case='rmri',phase=0,view='ax');S=dict(case='rmri',phase=1,view='sag');C=dict(case='rmri',phase=2,view='cor');P=dict(case='mpelvis');G=dict(case='gmri',phase=0)
def nm(b,s,key,label,opts,reg,ask='What is arrowed?',**k):
    i=len(Q)%5; o=list(opts); o.insert(i,label); assert len(set(o))==5,o
    Q.append(dict(b,s=s,type='name',key=key,label=label,ask=ask,opts=o,a=i,region=reg,**k))
def lv(b,s,key,label,opts,reg,ask='The outlined area is which nodal region?',**k):
    i=len(Q)%5; o=list(opts); o.insert(i,label); assert len(set(o))==5,o
    Q.append(dict(b,s=s,type='level',mark='outline',key=key,label=label,ask=ask,opts=o,a=i,region=reg,**k))
def tap(b,s,key,label,ask,reg,**k): Q.append(dict(b,s=s,type='tap',key=key,label=label,ask=ask,region=reg,**k))
Q=[]
nm(S,119,'rectum_mid','Middle third of the rectum',['Upper third of the rectum','Lower third of the rectum','Anal canal','Sigmoid colon'],RE)
tap(S,117,'rectum_upper','Upper third of the rectum','Tap the upper third of the rectum.',RE)
nm(S,118,'colon_sigmoid_rmr','Sigmoid colon',['Bladder','Rectum','Seminal vesicles','Small bowel'],RE,ask='What is the arrowed bright structure?',cols=(.25,.55))
nm(S,127,'prostate_rmr','Prostate',['Bladder','Seminal vesicles','Pubic symphysis','Penile bulb'],RE,ask='What is the arrowed organ?')
tap(A,117,'seminal_vesicles_rmr','Seminal vesicles','Tap a seminal vesicle.',RE,zoom=.6)
nm(A,88,'rectum_mid','Rectum (thickened by tumour)',['Prostate','Bladder','Anal canal','Sigmoid colon'],RE,zoom=.7)
lv(A,130,'space_mesorectum_mr','Mesorectum',['Ischioanal fossa','Presacral space','Obturator region','Parametrium'],ME,ask='The outlined area is which space?',zoom=.7)
tap(A,127,'mesorectal_fascia','Mesorectal fascia','Tap the mesorectal fascia.',ME,zoom=.6)
nm(A,104,'mesorectal_fascia','Mesorectal fascia',['Levator ani','Muscularis propria','External sphincter','Peritoneum'],ME,ask='The arrow tip is on a thin dark line in the fat. What is it?',zoom=.5,cols=(.65,.72),rows=(.48,.6))
tap(C,71,'space_mesorectum_mr','Mesorectum','Tap the mesorectum.',ME)
nm(C,96,'levator_ani','Levator ani',['Obturator internus','External sphincter','Mesorectal fascia','Piriformis'],AN,ask='What is the arrowed dark band?',zoom=.6,cols=(.37,.42),rows=(.58,.67))
tap(C,78,'external_sphincter','External sphincter','Tap the external sphincter.',AN)
nm(A,19,'external_sphincter','External sphincter',['Internal sphincter','Levator ani','Penile bulb','Obturator internus'],AN,ask='What is the arrowed ring of muscle?',zoom=.5,cols=(.53,.6),rows=(.68,.76))
nm(A,30,'anal_canal_inner','Anal canal and internal sphincter',['External sphincter','Penile bulb','Prostate apex','Lower rectum'],AN,zoom=.5)
lv(A,40,'space_ischioanal_mr_right','Ischioanal fossa',['Mesorectum','Presacral space','Obturator region','Femoral triangle'],AN,ask='The outlined area is which space?',zoom=.7)
tap(C,86,'space_ischioanal_mr_left','Left ischioanal fossa','Tap the left ischioanal fossa.',AN)
tap(A,82,'obturator_internus_right','Obturator internus','Tap an obturator internus muscle.',AN,also=['obturator_internus_left'])
nm(A,147,'piriformis_left','Piriformis',['Gluteus maximus','Obturator internus','Levator ani','Iliopsoas'],AN,ask='What is the arrowed muscle?')
nm(A,192,'internal_iliac_vessels_left','Internal iliac vessels',['External iliac vein','External iliac artery','Ureter','Sacral nerve root'],NO,ask='What are the arrowed dark structures?',zoom=.6)
nm(A,168,'external_iliac_vein_right','External iliac vein',['Internal iliac vein','Superior rectal vein','Obturator nerve','Femoral vein'],NO,ask='What is the arrowed vessel?',zoom=.6)
N5=['Obturator','Internal iliac','External iliac','Presacral','Inguinal']
def nd(s,key,name,**k): lv(dict(P,view='ax'),s,key,name,[n for n in N5 if n!=name],NO,zoom=.7,**k)
nd(94,'nodes_obturator_male_left','Obturator')
nd(143,'nodes_presacral_male','Presacral')
nd(128,'nodes_internal_iliac_male_right','Internal iliac')
nd(58,'nodes_inguinal_male_left','Inguinal')
nm(dict(P,view='ax'),30,'anal_canal','Anal canal',['Prostate','Lower rectum','Penile bulb','Coccyx'],AN,zoom=.6)
nm(dict(P,view='ax'),100,'rectum_male','Rectum',['Sigmoid colon','Bladder','Seminal vesicles','Small bowel'],RE,zoom=.7)
tap(dict(P,view='sag'),180,'urinary_bladder_male','Bladder','Tap the bladder.',OA)
tap(dict(P,view='ax'),190,'small_bowel_male','Small bowel','Tap a loop of small bowel.',OA)
nm(dict(P,view='cor'),110,'femoral_head_left','Femoral head',['Greater trochanter','Ischial tuberosity','Acetabulum','Lesser trochanter'],OA,ask='What is the arrowed bone?',win='bone')
nm(dict(G,view='sag'),140,'cervix_mr','Cervix',['Prostate','Bladder','Rectum','Sigmoid colon'],OA,ask='In this woman, which organ in front of the rectum is arrowed?')
if __name__=='__main__':
    out=qtools.build(Q,'rcs'); path=os.path.join(vol.SITE,'tests.json'); T=json.load(open(path)); raw=open(path).read()
    T['rectal']={'title':'Rectum and anal canal test','version':1,'mins':20,
     'intro':'Thirty questions on the rectum and anal canal: structures to find or name on MRI and CT, questions on anatomy as seen on imaging, and clinical questions on guidelines. Each sitting draws a fresh set.',
     'wifi':'The test can load the male pelvis MRI and CT and the female pelvis MRI (up to about 50 MB), so use Wi-Fi if you can.','review':True,'pool':{'file':'mcq.json','m':'rectal'},'draw':{'spot':12,'mcq':12,'clinical':6},'questions':out}
    json.dump(T,open(path,'w'),indent=1,ensure_ascii='\\u' in raw); print('wrote',len(out),'spotters')
