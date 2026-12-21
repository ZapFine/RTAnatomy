import nibabel as nib,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a=np.asarray(nib.load('nii/Prostate-MRI-US-Biopsy-0486.nii.gz').dataobj).astype(float); hi=np.percentile(a,99.5)
s=np.asarray(nib.load('seg_native.nii.gz').dataobj); ids=[int(v) for v in sys.argv[1].split(',')]; zs=[int(v) for v in sys.argv[2].split(',')]
x0,x1,y0,y1=[int(v) for v in sys.argv[3].split(',')]
cs=['r','c','y','lime','m','orange','w','b']
fig,ax=plt.subplots(1,len(zs),figsize=(9*len(zs),9))
for A,z in zip(np.atleast_1d(ax),zs):
    A.imshow(a[x0:x1,y0:y1,z].T,cmap='gray',origin='lower',vmax=hi)
    for i,c in zip(ids,cs): A.contour((s[x0:x1,y0:y1,z]==i).T,[.5],colors=c,linewidths=1.5)
    A.set_title(z); A.axis('off')
plt.tight_layout(); plt.savefig(sys.argv[4],dpi=40)
