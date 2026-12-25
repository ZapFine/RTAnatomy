import sys,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[2]; out=sys.argv[1]; offs=[int(x) for x in sys.argv[3].split(',')]
im=nib.as_closest_canonical(nib.load(f)); v=im.get_fdata(); z=im.header.get_zooms(); v=v/np.percentile(v,99.5)
fig,ax=plt.subplots(1,len(offs),figsize=(7*len(offs),8))
for a,o in zip(np.atleast_1d(ax),offs):
    a.imshow(v[v.shape[0]//2+o].T,cmap='gray',origin='lower',vmin=0,vmax=1,aspect=z[2]/z[1]); a.axis('off'); a.set_title(str(o))
plt.tight_layout(); plt.savefig(out,dpi=60)
