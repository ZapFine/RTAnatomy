"""Working grid for `breast`: the chest crop (nii/br_ts.nii.gz) resampled to cubes. CT cubic, label maps nearest."""
import numpy as np, nibabel as nib, sys, os
from scipy import ndimage as ndi
W='/root/w'; MM=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
im=nib.load(f'{W}/nii/br_ts.nii.gz'); sx,sy,sz=[float(v) for v in im.header.get_zooms()[:3]]
a=np.asarray(im.dataobj).astype(np.float32)
n=[int(round(a.shape[i]*s/MM)) for i,s in enumerate((sx,sy,sz))]
co=[(np.arange(n[i])+0.5)*MM/s-0.5 for i,s in enumerate((sx,sy,sz))]
aff=np.diag([-MM,-MM,MM,1.0]); aff[:3,3]=im.affine[:3,3]
if 'ct' in sys.argv or not os.path.exists(f'{W}/nii/work.nii.gz'):
    G=np.meshgrid(co[0],co[1],indexing='ij'); ct=np.empty(n,np.int16)
    sp=ndi.spline_filter(a,order=3,mode='mirror',output=np.float32)
    for k in range(n[2]):
        ct[:,:,k]=np.clip(np.rint(ndi.map_coordinates(sp,[G[0],G[1],np.full(G[0].shape,co[2][k])],order=3,prefilter=False,mode='mirror')),-1024,3071)
    del sp; nib.save(nib.Nifti1Image(ct,aff),f'{W}/nii/work.nii.gz'); print('ct',ct.shape)
idx=[np.clip(np.rint(c).astype(int),0,a.shape[i]-1) for i,c in enumerate(co)]
for task in ('total','breasts','abdominal_muscles','thigh_shoulder_muscles','trunk_cavities'):
    try: s=np.asarray(nib.load(f'{W}/seg/{task}.nii.gz').dataobj).astype(np.uint8)
    except Exception as e: print('skip',task); continue
    nib.save(nib.Nifti1Image(s[np.ix_(*idx)],aff),f'{W}/seg/w_{task}.nii.gz'); print(task,np.unique(s).size-1,'labels')
NX0,NZ0=104,270
for task in ('headneck_bones_vessels','headneck_muscles'):
    try: s=np.asarray(nib.load(f'{W}/seg/{task}.nii.gz').dataobj).astype(np.uint8)
    except Exception as e: print('skip',task); continue
    full=np.zeros(a.shape,np.uint8); full[NX0:NX0+s.shape[0],:,NZ0:NZ0+s.shape[2]]=s
    nib.save(nib.Nifti1Image(full[np.ix_(*idx)],aff),f'{W}/seg/w_{task}.nii.gz'); print(task,np.unique(s).size-1,'labels')
