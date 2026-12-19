"""Join the six blocks of the TotalSegmentator `abdominal_muscles` task (run in pieces to fit in memory) into one label map on the chest crop."""
import numpy as np, nibabel as nib
W='/root/w'; im=nib.load(f'{W}/nii/br_ts.nii.gz'); full=np.zeros(im.shape,np.uint8)
X=dict(R=(0,280),L=(232,512)); Z=dict(a=(0,180),b=(150,330),c=(290,430))
# in the overlaps use the block whose edge is further away: side blocks meet at x=256, z blocks at 165 and 310
for h,(x0,x1) in X.items():
    xa,xb=(0,256) if h=='R' else (256,512)
    for c,(z0,z1) in Z.items():
        za,zb=dict(a=(0,165),b=(165,310),c=(310,430))[c]
        try: s=np.asarray(nib.load(f'{W}/seg/abm_{h}{c}.nii.gz').dataobj).astype(np.uint8)
        except Exception as e: print('missing',h,c); continue
        full[xa:xb,:,za:zb]=s[xa-x0:xb-x0,:,za-z0:zb-z0]
nib.save(nib.Nifti1Image(full,im.affine),f'{W}/seg/abdominal_muscles.nii.gz'); print(np.bincount(full.ravel())[1:])
