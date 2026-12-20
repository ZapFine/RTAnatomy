"""FastSurfer/HypVINN label maps (conformed space) onto the 0.8 mm working grid, nearest neighbour."""
import nibabel as nib, numpy as np, sys
from scipy import ndimage as ndi
src,out=sys.argv[1],sys.argv[2]
g=nib.load('/root/w/g2/t1c.nii.gz'); G=g.affine; dims=g.shape
im=nib.load(src); a=np.asarray(im.dataobj).astype(np.int32)
M=np.linalg.inv(im.affine)@G
o=ndi.affine_transform(a,M[:3,:3],M[:3,3],output_shape=dims,order=0,mode='constant',cval=0)
nib.save(nib.Nifti1Image(o.astype(np.int16),G),out); print(out,np.unique(o).size)
