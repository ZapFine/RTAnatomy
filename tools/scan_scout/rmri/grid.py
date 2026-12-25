"""rmri: CMB-CRC MSB-01262. Axial, sagittal and coronal T2 BLADE onto one RAS grid (true axial: axial T2 frame is patient axes)."""
import nibabel as nib,numpy as np
from scipy import ndimage as ndi
H=0.75
F={'ax':'nii/MSB-01262_5_AX_T2_BLADE.nii.gz','sag':'nii/MSB-01262_3_SAG_T2_BLADE.nii.gz','cor':'nii/MSB-01262_6_COR_T2_BLADE.nii.gz'}
def ext(f):
    i=nib.load(f); c=np.array(np.meshgrid(*[(-.5,s-.5) for s in i.shape[:3]],indexing='ij')).reshape(3,-1); p=(i.affine[:3,:3]@c).T+i.affine[:3,3]; return p.min(0),p.max(0)
for k,f in F.items(): print(k,np.round(ext(f),1).tolist(), np.round(nib.load(f).affine,2).tolist())
lo,hi=ext(F['ax']); n=np.round((hi-lo)/H).astype(int); A=np.diag([H,H,H,1.]); A[:3,3]=lo+H/2; print(n,n.prod()/1e6)
for k,f in F.items():
    i=nib.load(f); d=np.asarray(i.dataobj).astype(np.float32); M=np.linalg.inv(i.affine)@A
    v=ndi.affine_transform(d,M[:3,:3],M[:3,3],output_shape=tuple(n),order=3,mode='nearest')
    ok=ndi.affine_transform(np.ones(np.array(d.shape),np.float32),M[:3,:3],M[:3,3],output_shape=tuple(n),order=1,mode='grid-constant',cval=0)>0.4
    v=np.clip(v,0,None); v[~ok]=0; print(k,ok.mean()); nib.save(nib.Nifti1Image(v,A),f'g_{k}.nii.gz')
