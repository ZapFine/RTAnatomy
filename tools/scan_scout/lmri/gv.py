import nibabel as nib, numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C='/root/w/lm/'; SP=(0.75,0.55,0.6)
names=sys.argv[2].split(','); mode=sys.argv[1]; pos=[float(v) for v in sys.argv[3].split(',')]; out=sys.argv[4]
seg=None
if len(sys.argv)>5: seg=np.asarray(nib.load(sys.argv[5]).dataobj)
rows=len(names); cols=len(pos)
fig,ax=plt.subplots(rows,cols,figsize=(cols*(5.2 if mode!='sag' else 3.6),rows*(4.8 if mode=='ax' else 7.5)),squeeze=False)
for r,n in enumerate(names):
    a=np.asarray(nib.load(C+n+'.nii.gz').dataobj); v=np.percentile(a[a>0],99.6)
    for c,p in enumerate(pos):
        if mode=='ax': i=int(p*a.shape[2]); sl=a[::-1,:,i].T; sg=seg[::-1,:,i].T if seg is not None else None; asp=SP[1]/SP[0]
        elif mode=='sag': i=int(p*a.shape[0]); sl=a[i,::-1,:].T; sg=seg[i,::-1,:].T if seg is not None else None; asp=SP[2]/SP[1]
        else: i=int(p*a.shape[1]); sl=a[::-1,i,:].T; sg=seg[::-1,i,:].T if seg is not None else None; asp=SP[2]/SP[0]
        ax[r,c].imshow(sl,cmap='gray',origin='lower',aspect=asp,vmax=v,interpolation='bilinear')
        if sg is not None:
            m=np.ma.masked_equal(sg,0); ax[r,c].imshow(m,cmap='tab20',origin='lower',aspect=asp,alpha=0.45,interpolation='nearest',vmin=0,vmax=40)
        ax[r,c].set_title(f'{n} {mode} {i}',fontsize=8); ax[r,c].axis('off')
plt.tight_layout(); plt.savefig(out,dpi=int(sys.argv[6]) if len(sys.argv)>6 else 70)
