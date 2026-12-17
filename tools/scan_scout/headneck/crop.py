import numpy as np, nibabel as nib
from scipy import ndimage as ndi
im=nib.load('nii/ap_fused.nii.gz'); v=np.asarray(im.dataobj).astype(np.int16)
X0,X1,Y0,Y1,Z0,Z1=40,350,62,392,70,420
v=v[X0:X1,Y0:Y1,Z0:Z1]
body=v>-350; body=ndi.binary_opening(body,np.ones((3,3,1),bool)); lab,k=ndi.label(body); sizes=ndi.sum(body,lab,range(1,k+1)); body=lab==(int(np.argmax(sizes))+1)
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
body=ndi.binary_dilation(body,iterations=2)
v=np.where(body,v,-1024).astype(np.int16)
aff=im.affine.copy(); aff[:3,3]=(im.affine@np.array([X0,Y0,Z0,1]))[:3]
nib.save(nib.Nifti1Image(v,aff),'nii/hn_ct.nii.gz'); print(v.shape, aff)
