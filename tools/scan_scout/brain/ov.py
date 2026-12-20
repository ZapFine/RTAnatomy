"""Overlay a label map on an image: ov.py img lab out x y z [fill]. Shows axial (z), coronal (y), sagittal (x)."""
import nibabel as nib,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from skimage.segmentation import find_boundaries
img,lab,out=sys.argv[1:4]; x,y,z=[int(v) for v in sys.argv[4:7]]
a=np.asarray(nib.load(img).dataobj).astype(float); L=np.asarray(nib.load(lab).dataobj).astype(int)
rng=np.random.RandomState(3); cols=rng.rand(L.max()+1,3)*0.8+0.2
def show(ax,im,lb,t):
    ax.imshow(np.rot90(im),cmap='gray',vmax=np.percentile(a,99.5))
    b=find_boundaries(lb,mode='inner'); rgba=np.zeros(lb.shape+(4,)); rgba[...,:3]=cols[lb]; rgba[...,3]=b*1.0
    ax.imshow(np.rot90(rgba)); ax.set_title(t); ax.axis('off')
fig,ax=plt.subplots(1,3,figsize=(21,8))
show(ax[0],a[:,:,z],L[:,:,z],f'ax z={z}'); show(ax[1],a[:,y,:],L[:,y,:],f'cor y={y}'); show(ax[2],a[x],L[x],f'sag x={x}')
plt.tight_layout(); plt.savefig(out,dpi=50)
