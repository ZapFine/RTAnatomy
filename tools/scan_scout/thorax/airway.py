"""Airway tree by region growing from the TotalSegmentator trachea; then split into trachea, right and left main bronchus (outside the lungs, below the carina)."""
import numpy as np, nibabel as nib
from scipy import ndimage as ndi
W='/root/w'
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj); t=np.asarray(nib.load(f'{W}/seg/w_total.nii.gz').dataobj)
tr=t==16; lung=(t>=10)&(t<=14)
sm=ndi.uniform_filter(ct.astype(np.float32),3)
best=None
for thr in (-960,-950,-940,-930,-920,-910):
    lab,k=ndi.label(sm<thr); ids=np.unique(lab[tr&(sm<thr)]); ids=ids[ids>0]
    if len(ids)==0: continue
    g=np.isin(lab,ids); v=int(g.sum()); print(thr,v)
    if v>250000: break   # leaked into the lungs
    best=g
air=best|tr
nib.save(nib.Nifti1Image(air.astype(np.uint8),im.affine),f'{W}/seg/w_airway.nii.gz')
# carina: going down, the first slice where the airway near the midline is two separate pieces
zs=np.where(tr.any((0,1)))[0]; car=None
for z in range(zs[-1],0,-1):
    lab,k=ndi.label(air[:,:,z]); sz=np.bincount(lab.ravel())[1:]
    big=[i+1 for i,s in enumerate(sz) if s>=25]
    if len(big)>=2 and car is None and z<zs[-1]-40:
        cx=[np.where(lab==i)[0].mean() for i in big]; 
        if max(cx)-min(cx)>12: car=z; print('carina z',z,cx,sz); break
print('trachea z',zs[0],zs[-1])
