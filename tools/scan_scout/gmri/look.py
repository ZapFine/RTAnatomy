import sys,glob,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fs=sys.argv[2:]; out=sys.argv[1]
fig,ax=plt.subplots(len(fs),3,figsize=(15,5*len(fs)))
ax=np.atleast_2d(ax)
for i,f in enumerate(fs):
    im=nib.as_closest_canonical(nib.load(f)); v=im.get_fdata(); z=im.header.get_zooms()
    v=v/np.percentile(v,99.5)
    for j,(sl,asp) in enumerate([(v[v.shape[0]//2].T,z[2]/z[1]),(v[:,v.shape[1]//2].T,z[2]/z[0]),(v[:,:,v.shape[2]//2].T,z[1]/z[0])]):
        ax[i,j].imshow(sl,cmap='gray',origin='lower',vmin=0,vmax=1,aspect=asp); ax[i,j].axis('off')
    ax[i,0].set_title(f.split('/')[-1]+' %s %s'%(v.shape,tuple(round(x,2) for x in z)))
plt.tight_layout(); plt.savefig(out,dpi=50)
