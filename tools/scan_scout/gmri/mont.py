import sys,nibabel as nib,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[1]; out=sys.argv[2]; axis=int(sys.argv[3]); idx=[int(x) for x in sys.argv[4].split(',')]
crop=[int(x) for x in sys.argv[5].split(',')]; seg=sys.argv[6] if len(sys.argv)>6 else None
v=nib.load(f).get_fdata(); v=v/np.percentile(v[v>0],99.5)
S=np.asarray(nib.load(seg).dataobj) if seg else None
c=4; r=(len(idx)+c-1)//c
fig,ax=plt.subplots(r,c,figsize=(6*c,6*r)); ax=np.atleast_1d(ax).ravel()
for a,i in zip(ax,idx):
    s=np.take(v,i,axis).T[crop[2]:crop[3],crop[0]:crop[1]]
    a.imshow(s,cmap='gray',origin='lower',vmin=0,vmax=1)
    if S is not None:
        m=np.take(S,i,axis).T[crop[2]:crop[3],crop[0]:crop[1]]
        a.contour(m,levels=np.unique(m)[1:]-0.5 if m.max()>0 else [0.5],colors='r',linewidths=0.5)
    a.set_title(str(i)); 
    a.set_xticks(range(0,s.shape[1],20)); a.set_yticks(range(0,s.shape[0],20)); a.tick_params(labelsize=6); a.grid(color='y',lw=0.2,alpha=0.5)
for a in ax[len(idx):]: a.axis('off')
plt.tight_layout(); plt.savefig(out,dpi=48)
