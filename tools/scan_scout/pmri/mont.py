import nibabel as nib,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[1]; a=np.asarray(nib.load(f'nii/{f}.nii.gz').dataobj).astype(float); z=nib.load(f'nii/{f}.nii.gz').header.get_zooms()
hi=np.percentile(a,99.5); X,Y,Z=a.shape
fig,ax=plt.subplots(3,5,figsize=(20,12))
for i,k in enumerate(np.linspace(3,Z-4,10).astype(int)):
    ax.flat[i].imshow(a[:,:,k].T,cmap='gray',origin='lower',vmax=hi); ax.flat[i].set_title(str(k)); ax.flat[i].axis('off')
for i,x in enumerate(np.linspace(X*0.3,X*0.7,5).astype(int)):
    ax.flat[10+i].imshow(a[x,:,:].T,cmap='gray',origin='lower',vmax=hi,aspect=z[2]/z[1]); ax.flat[10+i].axis('off'); ax.flat[10+i].set_title('sag %d'%x)
plt.tight_layout(); plt.savefig(f'mont_{f}.png',dpi=40)
