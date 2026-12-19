import nibabel as nib, numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[1]; out=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 8
im=nib.as_closest_canonical(nib.load(f)); a=np.asarray(im.dataobj).astype(np.float32); z=im.header.get_zooms()
k=int(np.argmax(z[:3])); idx=np.linspace(0,a.shape[k]-1,n+2)[1:-1].astype(int) if a.shape[k]>n else range(a.shape[k])
idx=list(idx); cols=min(len(idx),6); rows=(len(idx)+cols-1)//cols
fig,ax=plt.subplots(rows,cols,figsize=(cols*5,rows*5)); ax=np.atleast_2d(ax)
for q in ax.ravel(): q.axis('off')
zz=[z[j] for j in range(3) if j!=k]; v=np.percentile(a,99.7)
for i,s in enumerate(idx):
    sl=np.take(a,s,axis=k); ax.ravel()[i].imshow(sl.T,cmap='gray',origin='lower',aspect=zz[1]/zz[0],vmax=v); ax.ravel()[i].set_title(str(s))
plt.tight_layout(); plt.savefig(out,dpi=int(sys.argv[4]) if len(sys.argv)>4 else 55)
