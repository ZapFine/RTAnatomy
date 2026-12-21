import nibabel as nib,numpy as np,json
from scipy import ndimage as ndi
I=nib.load('nii/Prostate-MRI-US-Biopsy-0486.nii.gz'); a=np.asarray(I.dataobj).astype(np.float32)
s=np.asarray(nib.load('ts/total_mr.nii').dataobj).astype(np.uint8)
p=np.asarray(nib.load('nii/seg_Segmentation_of_prostate.nii.gz').dataobj)>0
pz=np.load('pz.npy'); sv=np.load('sv.npy')
lab,k=ndi.label(sv); sz=ndi.sum(sv,lab,range(1,k+1)); sv=np.isin(lab,1+np.argsort(sz)[::-1][:2])
sm=ndi.gaussian_filter(a,(1.5,1.5,.5))
X,Y,Z=np.indices(a.shape)
bl=s==16
# rectum: TS lumen plus the dark wall around it
col=s==15
rec=col|(ndi.binary_dilation(col,np.ones((3,3,1)),iterations=7)&(sm<110)&~p&~sv&~bl)
rec=ndi.binary_closing(rec,np.ones((3,3,1)))
for z in range(a.shape[2]): rec[:,:,z]=ndi.binary_fill_holes(rec[:,:,z])
rec&=~p&~bl
zr=np.nonzero(col.any((0,1)))[0].min(); print('rectum lowest',zr)
# anal canal: below the rectum, non-fat tissue within 11 mm of a line running down and back
anal=np.zeros_like(p)
for z in range(8,zr):
    cx=125-(zr-z)*0.15; cy=96-(zr-z)*0.55
    d=np.hypot((X[:,:,z]-cx)*0.664,(Y[:,:,z]-cy)*0.664)
    m=(d<11)&(sm[:,:,z]<120)
    m=ndi.binary_opening(m,np.ones((3,3)))
    lb,n=ndi.label(m)
    if n: m=lb==lb[int(cx),int(cy)] if lb[int(cx),int(cy)] else lb==(np.argmax(ndi.sum(m,lb,range(1,n+1)))+1)
    anal[:,:,z]=ndi.binary_fill_holes(ndi.binary_closing(m,np.ones((5,5))))
anal&=~p
# penile bulb: bright midline tissue in the lowest slices
box=(X>105)&(X<150)&(Y>108)&(Y<168)&(Z<=4)
bb=box&(sm>np.percentile(sm[box],60))
lb,n=ndi.label(bb); bulb=lb==lb[127,135,2] if lb[127,135,2] else lb==(np.argmax(ndi.sum(bb,lb,range(1,n+1)))+1)
bulb=ndi.binary_closing(bulb,np.ones((5,5,1)))
for z in range(a.shape[2]): bulb[:,:,z]=ndi.binary_fill_holes(bulb[:,:,z])
print('bulb ml',bulb.sum()*0.664**2*1.5/1000, np.argwhere(bulb).mean(0))
# obturator internus: dark muscle on the inner face of each hip bone
oi={}
for side,hv in (('left',38),('right',39)):
    h=s==hv
    near=ndi.distance_transform_edt(~h,sampling=(0.664,0.664,1.5))<16
    inner=np.zeros_like(h)
    for z in range(a.shape[2]):
        xs=np.nonzero(h[:,:,z].any(1))[0]
        if len(xs)==0: continue
        for y in range(a.shape[1]):
            r=np.nonzero(h[:,y,z])[0]
            if len(r)==0: continue
            if side=='left': inner[r.max()+1:,y,z]=True
            else: inner[:r.min(),y,z]=True
    m=near&inner&(sm<70)&~p&~bl&~rec&~anal&(Z>=12)&(Y>70)&(Y<175)
    m&=~np.isin(s,[15,16,17,40,41,26,27,28,29])
    m=ndi.binary_opening(m,np.ones((3,3,1)))
    lb,n=ndi.label(m); m=lb==(np.argmax(ndi.sum(m,lb,range(1,n+1)))+1)
    oi[side]=m; print('OI',side,m.sum()*0.664**2*1.5/1000)
L=[]; seg=np.zeros(a.shape,np.uint8)
def add(key,name,cat,tier,m):
    i=len(L)+1; seg[m&(seg==0)]=i; L.append(dict(id=i,key=key,name=name,cat=cat,tier=tier))
add('prostate_pz_mr','Prostate: peripheral zone (draft split)','Organs','core',p&pz)
add('prostate_tz_mr','Prostate: transition and central zones, anterior stroma (draft split)','Organs','core',p&~pz)
add('seminal_vesicles_mr','Seminal vesicles (draft)','Organs','core',sv)
add('urinary_bladder_mr','Bladder','Organs','core',bl)
add('rectum_mr','Rectum','Organs','core',rec)
add('anal_canal_mr','Anal canal and sphincters (draft)','Organs','core',anal)
for v,key,name,cat,tier in [(39,'hip_right','Right hip bone','Bones','core'),(38,'hip_left','Left hip bone','Bones','core'),
    (37,'femur_right','Right femur (head and neck)','Bones','core'),(36,'femur_left','Left femur (head and neck)','Bones','core'),
    (18,'sacrum','Coccyx and lowest sacrum','Bones','sup'),
    (27,'external_iliac_artery_right','Right external iliac artery','Vessels','sup'),(26,'external_iliac_artery_left','Left external iliac artery','Vessels','sup'),
    (29,'external_iliac_vein_right','Right external iliac vein','Vessels','sup'),(28,'external_iliac_vein_left','Left external iliac vein','Vessels','sup'),
    (41,'gluteus_maximus_right','Right gluteus maximus','Muscles','exp'),(40,'gluteus_maximus_left','Left gluteus maximus','Muscles','exp'),
    (49,'iliopsoas_right','Right iliopsoas','Muscles','exp'),(48,'iliopsoas_left','Left iliopsoas','Muscles','exp')]:
    m=s==v; lb,n=ndi.label(m)
    if n>1: m=lb==(np.argmax(ndi.sum(m,lb,range(1,n+1)))+1)
    add(key,name,cat,tier,m)
for l in L: print(l['id'],l['key'],(seg==l['id']).sum())
nib.save(nib.Nifti1Image(seg,I.affine),'seg_native.nii.gz'); json.dump(L,open('labels_native.json','w'),indent=0)
