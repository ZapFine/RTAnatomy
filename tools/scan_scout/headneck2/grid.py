import nibabel as nib,numpy as np
from scipy import ndimage as ndi
im=nib.load('nii/hn.nii.gz'); v=np.asarray(im.dataobj); f=.5/.6796875; out=[]
for x in range(0,v.shape[0],30): out.append(np.clip(ndi.zoom(v[x:x+30].astype(np.float32),(1,1,f),order=3,mode='nearest',grid_mode=True),-1024,3071).round().astype(np.int16))
w=np.concatenate(out); a=im.affine.copy(); sz=.5*v.shape[2]/w.shape[2]; a[2,2]=sz; a[2,3]+=(sz-.5)/2
nib.save(nib.Nifti1Image(w,a),'nii/hn68.nii.gz'); print(w.shape,sz)
