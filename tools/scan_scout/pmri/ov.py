import nibabel as nib,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
img,seg,out=sys.argv[1:4]; zs=[int(v) for v in sys.argv[4].split(',')]; xs=[int(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else []
a=np.asarray(nib.load(img).dataobj).astype(float); s=np.asarray(nib.load(seg).dataobj).astype(int); zz=nib.load(img).header.get_zooms()
hi=np.percentile(a,99.5); n=len(zs)+len(xs); cols=4; rows=(n+cols-1)//cols
cm=plt.get_cmap('tab20')
fig,ax=plt.subplots(rows,cols,figsize=(6*cols,6*rows)); ax=np.atleast_1d(ax).ravel()
def show(A,im,sg,asp,t):
    A.imshow(im.T,cmap='gray',origin='lower',vmax=hi,aspect=asp)
    for v in np.unique(sg):
        if v: A.contour((sg==v).T,[0.5],colors=[cm(v%20)],linewidths=1)
        if v:
            p=np.argwhere(sg==v).mean(0); A.text(p[0],p[1],str(v),color='yellow',fontsize=9)
    A.set_title(t); A.axis('off')
for i,z in enumerate(zs): show(ax[i],a[:,:,z],s[:,:,z],1,'z%d'%z)
for j,x in enumerate(xs): show(ax[len(zs)+j],a[x],s[x],zz[2]/zz[1],'x%d'%x)
for k in range(n,len(ax)): ax[k].axis('off')
plt.tight_layout(); plt.savefig(out,dpi=40)
