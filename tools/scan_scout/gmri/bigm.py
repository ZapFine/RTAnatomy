import sys,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[1]; out=sys.argv[2]; axis=int(sys.argv[3]); idx=[int(x) for x in sys.argv[4].split(',')]; crop=[int(x) for x in sys.argv[5].split(',')]
seg=sys.argv[6] if len(sys.argv)>6 and sys.argv[6]!='-' else None
v=nib.load(f).get_fdata(); v=v/np.percentile(v[v>0],99.5)
S=np.asarray(nib.load(seg).dataobj) if seg else None
n=len(idx); c=2; r=(n+1)//2
fig,axs=plt.subplots(r,c,figsize=(9*c,9*r*(crop[3]-crop[2])/(crop[1]-crop[0])))
for a,i in zip(np.atleast_1d(axs).ravel(),idx):
    s=np.take(v,i,axis).T
    a.imshow(s,cmap='gray',origin='lower',vmin=0,vmax=1,extent=(-0.5,s.shape[1]-0.5,-0.5,s.shape[0]-0.5))
    if S is not None:
        m=np.take(S,i,axis).T
        for l in np.unique(m)[1:]: a.contour((m==l).astype(float),levels=[0.5],colors=[plt.cm.tab20(int(l)%20)],linewidths=1.2)
    a.set_xlim(crop[0],crop[1]); a.set_ylim(crop[2],crop[3]); a.set_title(str(i))
    a.set_xticks(range(crop[0],crop[1],10)); a.set_yticks(range(crop[2],crop[3],10)); a.tick_params(labelsize=6); a.grid(color='y',lw=0.3,alpha=0.5)
plt.tight_layout(); plt.savefig(out,dpi=60)
