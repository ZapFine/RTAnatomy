"""Zoomed overlay: ovz.py img lab out plane idx x0,x1,y0,y1 [img2]"""
import nibabel as nib,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from skimage.segmentation import find_boundaries
img,lab,out,pl,i,cr=sys.argv[1:7]; i=int(i); c=[int(v) for v in cr.split(',')]
imgs=[img]+sys.argv[7:]
L=np.asarray(nib.load(lab).dataobj).astype(int)
rng=np.random.RandomState(5); cols=rng.rand(L.max()+1,3)*0.7+0.3
def cut(v): s={'x':v[i],'y':v[:,i],'z':v[:,:,i]}[pl]; return s[c[0]:c[1],c[2]:c[3]]
fig,ax=plt.subplots(1,2*len(imgs),figsize=(9*len(imgs)*2,9))
for k,f in enumerate(imgs):
    a=np.asarray(nib.load(f).dataobj).astype(float); s=cut(a); lb=cut(L)
    for j,ov in enumerate((False,True)):
        x=ax[2*k+j]; x.imshow(s.T,origin='lower',cmap='gray',vmax=np.percentile(a,99.5))
        if ov:
            b=find_boundaries(lb,mode='inner'); rgba=np.zeros(lb.shape+(4,)); rgba[...,:3]=cols[lb]; rgba[...,3]=b
            x.imshow(np.transpose(rgba,(1,0,2)),origin='lower')
        x.set_title(f'{f.split("/")[-1]} {pl}={i}'); x.grid(alpha=.25)
plt.tight_layout(); plt.savefig(out,dpi=45)
