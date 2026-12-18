"""Working grid for `thorax`: crop of the chest series, resampled to 1 mm cubes. CT cubic, label maps nearest.
Input: nii/th_ts.nii.gz (series slices 390 to 812, rows 85 to 467), seg/total.nii.gz, and the two neck tasks run on nii/th_neck.nii.gz."""
import numpy as np, nibabel as nib, sys
from scipy import ndimage as ndi
W='/root/w'; MM=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
X0,X1,Y0,Y1,Z0,Z1=36,488,0,368,55,423
im=nib.load(f'{W}/nii/th_ts.nii.gz'); sx,sy,sz=[float(v) for v in im.header.get_zooms()[:3]]
a=np.asarray(im.dataobj)[X0:X1,Y0:Y1,Z0:Z1].astype(np.float32)
n=[int(round(a.shape[i]*s/MM)) for i,s in enumerate((sx,sy,sz))]
co=[(np.arange(n[i])+0.5)*MM/s-0.5 for i,s in enumerate((sx,sy,sz))]
G=np.meshgrid(*co,indexing='ij')
ct=np.empty(n,np.int16)
sp=ndi.spline_filter(a,order=3,mode='mirror',output=np.float32)
for k in range(n[2]):
    ct[:,:,k]=np.clip(np.rint(ndi.map_coordinates(sp,[G[0][:,:,k],G[1][:,:,k],G[2][:,:,k]],order=3,prefilter=False,mode='mirror')),-1024,3071)
del sp
aff=np.diag([-MM,-MM,MM,1.0]); aff[:3,3]=im.affine[:3,:3]@[X0,Y0,Z0]+im.affine[:3,3]
nib.save(nib.Nifti1Image(ct,aff),f'{W}/nii/work.nii.gz'); print('ct',ct.shape)
idx=[np.clip(np.rint(c).astype(int),0,a.shape[i]-1) for i,c in enumerate(co)]
def rs(lab): return lab[X0:X1,Y0:Y1,Z0:Z1][np.ix_(*idx)]
t=np.asarray(nib.load(f'{W}/seg/total.nii.gz').dataobj).astype(np.uint8)
nib.save(nib.Nifti1Image(rs(t),aff),f'{W}/seg/w_total.nii.gz')
NX0,NY0,NZ0=96,20,290
for task in ('headneck_bones_vessels','headneck_muscles'):
    try: s=np.asarray(nib.load(f'{W}/seg/{task}.nii.gz').dataobj).astype(np.uint8)
    except Exception as e: print('skip',task,e); continue
    full=np.zeros(t.shape,np.uint8); full[NX0:NX0+s.shape[0],NY0:NY0+s.shape[1],NZ0:NZ0+s.shape[2]]=s
    nib.save(nib.Nifti1Image(rs(full),aff),f'{W}/seg/w_{task}.nii.gz')
print('done')
