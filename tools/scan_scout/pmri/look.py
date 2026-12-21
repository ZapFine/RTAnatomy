import nibabel as nib,glob,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fs=sorted(glob.glob('nii/*.nii.gz'))
fig,ax=plt.subplots(len(fs),4,figsize=(16,4*len(fs)))
for r,f in enumerate(fs):
    a=np.asarray(nib.load(f).dataobj).astype(float); z=nib.load(f).header.get_zooms()
    hi=np.percentile(a,99.5); X,Y,Z=a.shape
    ims=[a[:,:,Z//2].T,a[:,:,Z//5].T,a[X//2,:,:].T,a[:,Y//2,:].T]
    asp=[1,1,z[2]/z[1],z[2]/z[0]]
    for c in range(4):
        ax[r,c].imshow(ims[c],cmap='gray',origin='lower',vmax=hi,aspect=asp[c]); ax[r,c].axis('off')
    ax[r,0].set_title(f.split('-')[-1],fontsize=14)
plt.tight_layout(); plt.savefig('look.png',dpi=45)
