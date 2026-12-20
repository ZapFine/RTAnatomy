import sys,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,out=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12
im=nib.as_closest_canonical(nib.load(f)); a=np.asarray(im.dataobj).astype(float)
hi=np.percentile(a,99.5); zs=np.linspace(a.shape[2]*0.08,a.shape[2]*0.95,n).astype(int)
c=4; r=(n+c-1)//c; fig,ax=plt.subplots(r,c,figsize=(c*4,r*4))
for i,z in enumerate(zs):
    x=ax.flat[i]; x.imshow(np.rot90(a[:,:,z]),cmap='gray',vmin=0,vmax=hi); x.set_title(str(z)); x.axis('off')
for x in ax.flat[n:]: x.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=60)
