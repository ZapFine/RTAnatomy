import nibabel as nib, numpy as np, glob, os, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
p=sys.argv[1]
fs=sorted(glob.glob(f'/root/w/nii/{p}/*.nii.gz'), key=lambda f:int(os.path.basename(f).split('_')[0]))
n=len(fs); cols=min(n,6); rows=(n+cols-1)//cols
fig,ax=plt.subplots(rows,cols,figsize=(cols*5,rows*5.2)); ax=np.atleast_2d(ax)
for a in ax.ravel(): a.axis('off')
for i,f in enumerate(fs):
    im=nib.as_closest_canonical(nib.load(f)); a=np.asarray(im.dataobj).astype(np.float32); z=im.header.get_zooms()
    k=int(np.argmax(z[:3])) if max(z[:3])>1.5*min(z[:3]) else 0
    if a.shape[0]<100 and k!=0: pass
    sl=np.take(a,a.shape[k]//2 if len(sys.argv)<3 else int(a.shape[k]*float(sys.argv[2])),axis=k)
    zz=[z[j] for j in range(3) if j!=k]
    v=np.percentile(sl,99.5)
    ax.ravel()[i].imshow(sl.T,cmap='gray',origin='lower',aspect=zz[1]/zz[0],vmax=v); ax.ravel()[i].set_title(os.path.basename(f)[:40],fontsize=9)
plt.tight_layout(); plt.savefig(f'/root/w/nii/{p}_look{"" if len(sys.argv)<3 else sys.argv[2]}.png',dpi=60)
