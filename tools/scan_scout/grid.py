"""Working grid: crop of a7_body, z resampled to the in-plane pixel size (isotropic 0.89 mm). CT cubic along z, masks nearest."""
import numpy as np, nibabel as nib, os, json
from scipy import ndimage as ndi
W='/home/claude/work'
X0,X1,Y0,Y1,Z0,Z1=64,428,40,340,58,600
im=nib.load(f'{W}/nii/a7_body.nii.gz'); a=np.asarray(im.dataobj[X0:X1,Y0:Y1,Z0:Z1]).astype(np.float32)
sx,sy,sz=[float(v) for v in im.header.get_zooms()[:3]]
N=a.shape[2]; M=int(round((N-1)*sz/sx))+1; nz=(N-1)*sz/(M-1)
zc=np.arange(M)*(N-1)/(M-1)
ct=ndi.map_coordinates(a,np.meshgrid(np.arange(a.shape[0]),np.arange(a.shape[1]),zc,indexing='ij'),order=3,mode='nearest',output=np.float32) if False else None
# cubic along z only (cheaper): spline filter along z then linear combination
co=ndi.spline_filter1d(a,3,axis=2,mode='mirror')
ct=np.empty(a.shape[:2]+(M,),np.int16)
for i,z in enumerate(zc):
    ct[:,:,i]=np.clip(np.rint(ndi.map_coordinates(co,np.array(np.meshgrid(np.arange(a.shape[0]),np.arange(a.shape[1]),[z],indexing='ij')),order=3,prefilter=False,mode='mirror')[:,:,0]),-1024,3071)
aff=np.diag([-sx,-sy,nz,1.0])
nib.save(nib.Nifti1Image(ct,aff),f'{W}/nii/work.nii.gz'); print(ct.shape,sx,sy,nz)
zi=np.rint(zc).astype(int)
os.makedirs(f'{W}/seg/work',exist_ok=True)
for f in sorted(os.listdir(f'{W}/seg/total')):
    m=np.asarray(nib.load(f'{W}/seg/total/{f}').dataobj[X0:X1,Y0:Y1,Z0:Z1])>0
    if m.any(): np.save(f'{W}/seg/work/{f[:-7]}.npy',np.packbits(m[:,:,zi]))
json.dump(dict(shape=list(ct.shape),crop=[X0,X1,Y0,Y1,Z0,Z1]),open(f'{W}/seg/work/_grid.json','w'))
print(len(os.listdir(f'{W}/seg/work')))
