"""Second step: cord, conus, cauda equina and CSF added to the label map; tidy; save labels.nii.gz"""
import nibabel as nib, numpy as np, json
from scipy import ndimage as ndi
C='/root/w/lm/'; ref=nib.load(C+'t2.nii.gz'); SP=np.array([0.75,0.55,0.6])
out=np.asarray(nib.load(C+'labels_ts.nii.gz').dataobj).astype(np.uint8); sac=np.load(C+'sac.npy'); dark=np.load(C+'dark.npy'); kid=json.load(open(C+'kid.json')); ztip=json.load(open(C+'ztip.json'))['ztip']
def big(m):
    lab,k=ndi.label(m)
    if k<2: return m
    s=ndi.sum(m,lab,range(1,k+1)); return lab==(int(np.argmax(s))+1)
inner=ndi.binary_erosion(sac,np.ones((3,3,1),bool))                 # keep off the dura
# cord: the thick dark tissue above the tip
cord=np.zeros_like(sac); cord[:,:,ztip:]=(dark&inner)[:,:,ztip:]
cord=big(ndi.binary_opening(cord,np.ones((3,5,3),bool))); cord=ndi.binary_closing(cord,np.ones((3,3,5),bool))
for z in range(ztip,cord.shape[2]): cord[:,:,z]=ndi.binary_fill_holes(cord[:,:,z])
cord=(ndi.gaussian_filter(cord.astype(np.float32),(1.6/SP[0],0.5/SP[1],1.0/SP[2]))>0.5)&sac; cord=big(cord)     # round off the 5 mm steps between sagittal slices
# roots: thin dark threads in the CSF, below the tip and beside the conus
# roots: darker than the CSF of the same level (under 72% of the bright CSF there), below the tip
t2a=np.asarray(nib.load(C+'axt2.nii.gz').dataobj); t2s=np.asarray(nib.load(C+'t2.nii.gz').dataobj)
roots=np.zeros_like(sac)
for z in range(0,ztip+1):
    m=inner[:,:,z]
    if m.sum()<20: continue
    src=t2a[:,:,z] if (t2a[:,:,z][m]>0).mean()>0.98 else t2s[:,:,z]
    refv=np.percentile(src[m],92); roots[:,:,z]=m&(src<0.72*refv)
lab,k=ndi.label(roots); s=ndi.sum(roots,lab,range(1,k+1)); roots=np.isin(lab,[i+1 for i in range(k) if s[i]>=6])
ncon=int(round(28/SP[2]))                                             # conus: the tapering last 28 mm of the cord
conus=cord.copy(); conus[:,:,ztip+ncon:]=False; cordup=cord&~conus
out[sac]=kid['thecal_sac']; out[roots]=kid['cauda_equina']; out[conus]=kid['conus']; out[cordup]=kid['spinal_cord']
cnt=np.bincount(out.ravel(),minlength=len(kid)+1)
for k_,i in kid.items(): print(k_,i,cnt[i], 'z',*(lambda p:(p[:,2].min(),p[:,2].max()))(np.argwhere(out==i)) if cnt[i] else '')
nib.save(nib.Nifti1Image(out,ref.affine),C+'labels.nii.gz')
