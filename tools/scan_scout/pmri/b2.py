import nibabel as nib,numpy as np
from scipy import ndimage as ndi
a=np.asarray(nib.load('nii/Prostate-MRI-US-Biopsy-0486.nii.gz').dataobj).astype(np.float32)
s=np.asarray(nib.load('ts/total_mr.nii').dataobj).astype(np.uint8)
p=np.asarray(nib.load('nii/seg_Segmentation_of_prostate.nii.gz').dataobj)>0
sm=ndi.gaussian_filter(a,(1,1,0.5)); bv=np.median(sm[s==16])
X,Y,Z=np.indices(a.shape)
bl=ndi.binary_dilation(s==16,iterations=3); re=ndi.binary_dilation(s==15,iterations=2)
box=(X>65)&(X<190)&(Y>92)&(Y<130)&(Z>=41)
core=box&(sm>1.05*bv)&~bl&~re&~p
box&=(Z<=55)
core&=box
lab0,k0=ndi.label(core); sz0=ndi.sum(core,lab0,range(1,k0+1)); sv=np.isin(lab0,1+np.nonzero(sz0>15)[0])
sv=ndi.binary_closing(ndi.binary_dilation(sv,np.ones((5,5,1))),np.ones((5,5,1)))&~bl&~re&~p&box   # add the wall
lab,k=ndi.label(sv); sz=ndi.sum(sv,lab,range(1,k+1)); o=np.argsort(sz)[::-1]; print(sz[o][:8])
sv=np.isin(lab,1+o[sz[o]>250])
print('sv ml',sv.sum()*0.664**2*1.5/1000, 'z',np.nonzero(sv.any((0,1)))[0][[0,-1]])
np.save('sv.npy',sv)
# zones v2
sm2=ndi.gaussian_filter(a,(2,2,1)); v=sm2[p]
dark=p&(sm2<np.percentile(v,50))
dark=ndi.binary_closing(dark,np.ones((5,5,2)))
for z in range(a.shape[2]): dark[:,:,z]=ndi.binary_fill_holes(dark[:,:,z])
lab,k=ndi.label(dark); sz=ndi.sum(dark,lab,range(1,k+1)); dark=lab==(np.argmax(sz)+1)
pz=p&~dark
# keep only posterior/lateral part: below centre line of each slice +4 vox
for z in np.nonzero(p.any((0,1)))[0]:
    ys=np.nonzero(p[:,:,z].any(0))[0]; cy=(ys.min()+ys.max())/2
    pz[:,:,z]&=(Y[:,:,z]<cy+0.15*(ys.max()-ys.min()))
pz=ndi.binary_opening(pz,np.ones((3,3,1)))
lab,k=ndi.label(pz); sz=ndi.sum(pz,lab,range(1,k+1)); pz=np.isin(lab,1+np.nonzero(sz>150)[0])
pz=(ndi.gaussian_filter(pz.astype(float),(1.2,1.2,0.6))>0.5)&p
print('pz frac',pz.sum()/p.sum())
np.save('pz.npy',pz)
