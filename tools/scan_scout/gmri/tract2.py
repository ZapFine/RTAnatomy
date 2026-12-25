import numpy as np,nibabel as nib
from scipy import ndimage as ndi
T=nib.load('g/o_ax_0.75.nii.gz'); v=T.get_fdata().astype(np.float32); v/=np.percentile(v[v>0],99.5)
sm=ndi.gaussian_filter(v,(0.8,0.8,0.3)); P=np.load('g/tract_poly.npy')
ts=np.asarray(nib.load('ts/ax_total.nii').dataobj)
urine=(ts==16)&(sm>0.8); urine=ndi.binary_dilation(urine,iterations=2)
m=P&(sm<0.57)&~urine
out=np.zeros_like(m)
for z in range(m.shape[2]):
    s=ndi.binary_opening(m[:,:,z],iterations=1)
    lab,n=ndi.label(s)
    if n==0: continue
    sz=ndi.sum(s,lab,range(1,n+1)); keep=[i+1 for i,q in enumerate(sz) if q>=max(60,0.15*sz.max())]
    s=np.isin(lab,keep); s=ndi.binary_closing(s,iterations=3); s=ndi.binary_fill_holes(s)
    out[:,:,z]=s&P[:,:,z]|ndi.binary_fill_holes(s)&P[:,:,z]
out=ndi.binary_closing(out,np.ones((3,3,3)),iterations=1)&P
for z in range(out.shape[2]): out[:,:,z]=ndi.binary_fill_holes(out[:,:,z])
lab,n=ndi.label(out); sz=ndi.sum(out,lab,range(1,n+1)); out=lab==(np.argmax(sz)+1)
print('vol cc',out.sum()*0.75**3/1000)
seg=np.zeros(out.shape,np.uint8); seg[out]=1; seg[(ts==16)&~out]=2; seg[(ts==15)&~out]=3
nib.save(nib.Nifti1Image(seg,T.affine),'g/tract_try.nii.gz')
