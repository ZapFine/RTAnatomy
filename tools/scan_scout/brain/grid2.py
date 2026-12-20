"""Every series onto one RAS grid, with the rigid move found by reg.py (fixed = 3D T1 + contrast)."""
import nibabel as nib, numpy as np, sys, os, SimpleITK as sitk
from scipy import ndimage as ndi
N='/root/w/nii/C3L-01330_'; GD='/root/w/g/'; OUT=sys.argv[2] if len(sys.argv)>2 else '/root/w/g2/'
os.makedirs(OUT,exist_ok=True)
SP=float(sys.argv[1]); lo=np.array([-95.,-105.,-100.]); hi=np.array([87.,123.,88.])
dims=np.round((hi-lo)/SP).astype(int); G=np.diag([SP,SP,SP,1.]); G[:3,3]=lo
def tmat(name):
    f=GD+name+'.tfm'
    if not os.path.exists(f): return np.eye(4)
    t=sitk.ReadTransform(f)
    if t.GetName()=='CompositeTransform': t=sitk.CompositeTransform(t).GetNthTransform(0)
    t=sitk.Euler3DTransform(t); R=np.array(t.GetMatrix()).reshape(3,3); c=np.array(t.GetCenter()); tr=np.array(t.GetTranslation())
    A=np.eye(4); A[:3,:3]=R; A[:3,3]=c+tr-R@c      # in grid coords (origin 0)
    S=np.eye(4); S[:3,3]=lo; return S@A@np.linalg.inv(S)   # in world RAS
def put(name,out,order=1):
    im=nib.as_closest_canonical(nib.load(N+name+'.nii.gz')); a=np.asarray(im.dataobj).astype(np.float32); z=np.array(im.header.get_zooms()[:3])
    s=[(0.5*SP/zz if SP>zz*1.2 else 0) for zz in z]
    if any(s): a=ndi.gaussian_filter(a,s)
    M=np.linalg.inv(im.affine)@tmat(out)@G
    o=ndi.affine_transform(a,M[:3,:3],M[:3,3],output_shape=tuple(dims),order=order,mode='constant',cval=0)
    cov=ndi.affine_transform(np.ones(a.shape,np.float32),M[:3,:3],M[:3,3],output_shape=tuple(dims),order=0,mode='constant',cval=0)
    o[cov<0.5]=0; o=np.maximum(o,0)
    nib.save(nib.Nifti1Image(o,G),OUT+out+'.nii.gz'); print(out,o.shape)
for n,o_ in [('11_AX_3D_SPGR','t1c'),('4_AX_T1','t1'),('5_Ax_T2_FSE_H','t2'),('6_Ax_Flair_irFSE_H','flair')]:
    put(n,o_, 3 if o_=='t1c' else 1)
