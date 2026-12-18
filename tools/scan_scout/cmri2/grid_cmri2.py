"""Put every series of the MSB-01896 cervical MRI onto one grid (the frame of the sagittal T2), cropped to the spine."""
import nibabel as nib, numpy as np
from scipy import ndimage as ndi
N='/root/w/nii/MSB-01896/'; OUT='/root/w/cm/'
ref=nib.as_closest_canonical(nib.load(N+'301_CSAI_T2_SAG.nii.gz'))
A=ref.affine; zr=np.array(ref.header.get_zooms()[:3]); D=A[:3,:3]/zr          # unit axes: x=R, y=A, z=S (tilted 15 degrees)
SP=np.array([0.7,0.45,0.45]); W=np.array([96.0,111.0,192.0])
dims=np.round(W/SP).astype(int)
o=nib.affines.apply_affine(A,[9,166,0]) - D[:,0]*W[0]/2                      # start: 48 mm right of the mid slice, y index 166, bottom
G=np.eye(4); G[:3,:3]=D*SP; G[:3,3]=o
print('dims',dims)
def put(name, out, sig_mm=(0,0,0)):
    im=nib.as_closest_canonical(nib.load(N+name+'.nii.gz')); a=np.asarray(im.dataobj).astype(np.float32); z=np.array(im.header.get_zooms()[:3])
    # anti-alias only along axes that are being made coarser
    s=[ (0.5*sp/zz if sp>zz*1.2 else 0) for sp,zz in zip(SP,z)]
    if any(s): a=ndi.gaussian_filter(a,s)
    M=np.linalg.inv(im.affine)@G
    assert np.allclose(M[:3,:3]-np.diag(np.diag(M[:3,:3])),0,atol=2e-3), M
    out_a=ndi.affine_transform(a,M[:3,:3],M[:3,3],output_shape=tuple(dims),order=1,mode='constant',cval=0)
    # mark where the series has no data
    cov=ndi.affine_transform(np.ones(a.shape,np.float32),M[:3,:3],M[:3,3],output_shape=tuple(dims),order=0,mode='constant',cval=0)
    out_a[cov<0.5]=0
    nib.save(nib.Nifti1Image(out_a,G),OUT+out+'.nii.gz'); print(out, out_a.shape, float(out_a.max()), 'covered', round(float(cov.mean()),2))
for n,o_ in [('602_mpr_axial','t2_3d'),('301_CSAI_T2_SAG','t2'),('401_CSAI_T1_SAG','t1'),('501_CSAI_STIR_SAG','stir'),('801_CSAI_STIR_SAG','stir2'),('1001_T1_SAG_FS_POST','t1c'),('701_AX_T2','axt2'),('901_AX_T1','axt1'),('1101_T1_AX_FS_POST','axt1c')]:
    put(n,o_)
