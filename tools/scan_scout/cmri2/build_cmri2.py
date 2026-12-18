"""Label map for the new cmri2 (MSB-01896) on the common grid. Same keys as the old cmri2."""
import nibabel as nib, numpy as np, json
from scipy import ndimage as ndi
C='/root/w/cm/'; L=lambda p: np.asarray(nib.load(C+p).dataobj)
ref=nib.load(C+'t2_3d.nii.gz'); t2=L('t2_3d.nii.gz').astype(np.float32)
V=['C1','C2','C3','C4','C5','C6','C7','T1','T2','T3']
keys=['spinal_cord','csf']+['vertebrae_'+v for v in V]+['disc_T2_T3','disc_T1_T2','disc_C7_T1','disc_C6_C7','disc_C5_C6','disc_C4_C5','disc_C3_C4','disc_C2_C3']
kid={k:i+1 for i,k in enumerate(keys)}
out=np.zeros(t2.shape,np.uint8)
vert=np.zeros(t2.shape,np.uint8)
for i,v in enumerate(V):
    m=L(f'ts_vert/vertebrae_{v}.nii.gz')>0
    lab,k=ndi.label(m)
    if k>1: s=ndi.sum(m,lab,range(1,k+1)); m=lab==(int(np.argmax(s))+1)
    vert[m]=i+1
# canal -> CSF and cord by signal on the 3D T2
canal=L('ts_total/spinal_cord.nii.gz')>0
can=ndi.binary_dilation(canal,iterations=3)&(vert==0)
vals=t2[canal]; 
from skimage.filters import threshold_otsu
th=threshold_otsu(vals); print('otsu',th, np.percentile(vals,[10,50,90]))
csf=can&(t2>th)
lab,k=ndi.label(csf); s=ndi.sum(csf,lab,range(1,k+1)); csf=lab==(int(np.argmax(s))+1)
# cord: the darker tissue inside the canal (TotalSegmentator canal plus CSF, filled slice by slice, edge trimmed)
full=canal|csf
for z in range(t2.shape[2]): full[:,:,z]=ndi.binary_fill_holes(ndi.binary_closing(full[:,:,z],np.ones((3,3)),iterations=2))
inner=ndi.binary_erosion(full,np.ones((3,3,1),bool),iterations=2)
sm=ndi.gaussian_filter(t2,(0.7,1,1))
cord=inner&(sm<=th*0.95)&~csf
cord=ndi.binary_opening(cord,np.ones((3,3,3),bool))
lab,k=ndi.label(cord); s_=ndi.sum(cord,lab,range(1,k+1)); cord=lab==(int(np.argmax(s_))+1)
cord=ndi.binary_dilation(cord,np.ones((3,3,1),bool))&full&(sm<=th*1.1)
cord=ndi.binary_closing(cord,np.ones((3,3,3),bool))
for z in range(t2.shape[2]): cord[:,:,z]=ndi.binary_fill_holes(cord[:,:,z])
csf=(csf|(full&(sm>th)))&~cord
# the cord ends at the foramen magnum: stop at the top of C1
ztop=int(np.argwhere(vert==1)[:,2].max()); cord[:,:,ztop+1:]=False; csf[:,:,ztop+12:]=False
out[csf]=kid['csf']; out[cord]=kid['spinal_cord']
for i,v in enumerate(V): out[(vert==i+1)&(out==0)]=kid['vertebrae_'+v]
# discs: one label from TotalSegmentator, named by the two vertebrae each piece touches
d=L('ts_total/intervertebral_discs.nii.gz')>0
lab,k=ndi.label(d)
for j in range(1,k+1):
    m=lab==j
    if m.sum()<300: continue
    sh=ndi.binary_dilation(m,iterations=4)&~m; c=np.bincount(vert[sh],minlength=11)[1:]; top=np.argsort(c)[::-1][:2]
    if c[top[1]]==0: print('disc piece touches one vertebra only',j,m.sum(),V[top[0]]); continue
    a,b=sorted(top); 
    if b-a!=1: print('odd',j,a,b); continue
    key=f'disc_{V[a]}_{V[b]}'
    if key not in kid: print('no key',key,m.sum()); continue
    out[m&(out==0)|m&np.isin(out,[kid['vertebrae_'+V[a]],kid['vertebrae_'+V[b]]])]=kid[key]
cnt=np.bincount(out.ravel(),minlength=len(keys)+1)
for k_,i in kid.items(): print(k_,i,cnt[i])
nib.save(nib.Nifti1Image(out,ref.affine),C+'labels.nii.gz'); json.dump(kid,open(C+'kid.json','w'))
