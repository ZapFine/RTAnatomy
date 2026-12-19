import nibabel as nib, numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C='/root/w/lm/'; SP=(0.75,0.55,0.6); lab=np.asarray(nib.load(C+(sys.argv[1] if len(sys.argv)>1 else 'labels.nii.gz')).dataobj)
t2a=np.asarray(nib.load(C+'axt2.nii.gz').dataobj); t2s=np.asarray(nib.load(C+'t2.nii.gz').dataobj)
col={1:'yellow',2:'red',3:'cyan',4:'lime'}
p=np.argwhere(lab==4); cx=int(p[:,0].mean())
zs=[int(v) for v in sys.argv[2].split(",")]
fig,ax=plt.subplots(2,len(zs),figsize=(5*len(zs),10))
for i,z in enumerate(zs):
    q=np.argwhere(lab[:,:,z]==4); cxx,cy=(q.mean(0).astype(int) if len(q) else (cx,60))
    xs=slice(max(cxx-34,0),cxx+34); ys=slice(max(cy-34,0),cy+40)
    src=t2a if t2a[xs,ys,z].mean()>0 and (t2a[xs,ys,z]>0).mean()>0.9 else t2s
    for r in (0,1):
        ax[r,i].imshow(src[xs,ys,z][::-1].T,cmap='gray',origin='lower',aspect=SP[1]/SP[0],vmax=np.percentile(src,99.8))
        ax[r,i].axis('off'); ax[r,i].set_title(f'z{z} '+('ax' if src is t2a else 'sag src'),fontsize=8)
    for l,c in col.items():
        m=(lab[xs,ys,z]==l)[::-1].T
        if m.any(): ax[1,i].contour(m,[0.5],colors=c,linewidths=1.2)
plt.tight_layout(); plt.savefig(C+sys.argv[3],dpi=75)
xs=[cx-9,cx-4,cx,cx+5,cx+9]
fig,ax=plt.subplots(2,len(xs),figsize=(4.2*len(xs),18))
for i,x in enumerate(xs):
    for r in (0,1):
        ax[r,i].imshow(t2s[x,::-1,:].T[90:480,95:230],cmap='gray',origin='lower',aspect=SP[2]/SP[1],vmax=np.percentile(t2s,99.8)); ax[r,i].axis('off'); ax[r,i].set_title(x)
    for l,c in col.items():
        m=(lab[x,::-1,:]==l).T[90:480,95:230]
        if m.any(): ax[1,i].contour(m,[0.5],colors=c,linewidths=0.7)
plt.tight_layout(); plt.savefig(C+'n_sag.png',dpi=60)
