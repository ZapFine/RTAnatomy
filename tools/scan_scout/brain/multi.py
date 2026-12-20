import nibabel as nib,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,out,pl=sys.argv[1:4]; idx=[int(v) for v in sys.argv[4].split(',')]; c=[int(v) for v in sys.argv[5].split(',')]
a=np.asarray(nib.load(f).dataobj).astype(float); vmax=float(sys.argv[6]) if len(sys.argv)>6 else np.percentile(a,99.5)
n=len(idx); cc=min(n,4); r=(n+cc-1)//cc
fig,ax=plt.subplots(r,cc,figsize=(cc*6,r*6*(c[3]-c[2])/(c[1]-c[0])+0.5),squeeze=False)
for k,i in enumerate(idx):
    s={'x':a[i],'y':a[:,i],'z':a[:,:,i]}[pl][c[0]:c[1],c[2]:c[3]]
    x=ax.flat[k]; x.imshow(s.T,origin='lower',cmap='gray',vmax=vmax,extent=(c[0]-.5,c[1]-.5,c[2]-.5,c[3]-.5)); x.set_title(f'{pl}={i}'); x.grid(alpha=.3)
for x in ax.flat[n:]: x.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=50)
