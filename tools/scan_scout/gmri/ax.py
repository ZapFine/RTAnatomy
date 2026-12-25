import sys,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[2]; out=sys.argv[1]; n=int(sys.argv[3]); axis=int(sys.argv[4]) if len(sys.argv)>4 else 2
im=nib.as_closest_canonical(nib.load(f)); v=im.get_fdata(); z=im.header.get_zooms(); v=v/np.percentile(v,99.5)
idx=np.linspace(0,v.shape[axis]-1,n+2)[1:-1].astype(int)
c=4; r=(n+c-1)//c
fig,ax=plt.subplots(r,c,figsize=(5*c,5*r)); ax=ax.ravel()
for a,i in zip(ax,idx):
    s=np.take(v,i,axis); zz=[z[k] for k in range(3) if k!=axis]
    a.imshow(s.T,cmap='gray',origin='lower',vmin=0,vmax=1,aspect=zz[1]/zz[0]); a.set_title(str(i)); a.axis('off')
for a in ax[len(idx):]: a.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=55)
print(v.shape,z)
