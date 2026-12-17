import numpy as np, nibabel as nib
from scipy import ndimage as ndi
im=nib.load('nii/hn_ct.nii.gz'); ct=np.asarray(im.dataobj).astype(np.float32)
s=ndi.gaussian_filter(ct,1.0)
c=(144,94,178); print('HU at seed',s[c], 'nbhd', s[c[0]-4:c[0]+5:4,c[1]-4:c[1]+5:4,c[2]].round())
box=np.zeros(ct.shape,bool); box[c[0]-22:c[0]+22,c[1]-22:c[1]+22,c[2]-28:c[2]+28]=True
m=(s>s[c]-18)&(s<s[c]+16)&box
m=ndi.binary_opening(m,iterations=2); lab,k=ndi.label(m); m=lab==lab[c]; m=ndi.binary_dilation(m,iterations=1)&(s>-100)&(s<s[c]+25); m=ndi.binary_fill_holes(m)
w=np.where(m); print('vox',m.sum(),'ml',m.sum()*0.512/1000,[(int(i.min()),int(i.max())) for i in w], 'mean HU',ct[m].mean())
nib.save(nib.Nifti1Image(m.astype(np.uint8),im.affine),'seg/cyst.nii.gz')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,4,figsize=(28,7))
for i,(ax,k) in enumerate([('z',170),('z',180),('y',94),('x',144)]):
    if ax=='z': g=ct[90:200,40:150,k].T; mm=m[90:200,40:150,k].T
    elif ax=='y': g=ct[90:200,k,230:120:-1].T; mm=m[90:200,k,230:120:-1].T
    else: g=ct[k,40:150,230:120:-1].T; mm=m[k,40:150,230:120:-1].T
    a[i].imshow(np.clip((g+100)/300,0,1),cmap='gray'); a[i].contour(mm,[0.5],colors='y',linewidths=1); a[i].axis('off')
f.tight_layout(); f.savefig('png/cyst.png',dpi=45)
