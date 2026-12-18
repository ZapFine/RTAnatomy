"""Derived vessels for `thorax` on the 1 mm working grid: pulmonary artery (from the top of the TotalSegmentator heart label plus bright branches),
aorta split (ascending / arch / descending) and a density trace of the azygos vein. All drafts."""
import numpy as np, nibabel as nib, json
from scipy import ndimage as ndi
W='/root/w'
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj); t=np.asarray(nib.load(f'{W}/seg/w_total.nii.gz').dataobj)
sm=ndi.uniform_filter(ct.astype(np.float32),3)
out=np.zeros(ct.shape,np.uint8)   # 1 PA, 2 asc, 3 arch, 4 desc, 5 azygos
lung=(t>=10)&(t<=14)
# --- pulmonary artery
ZPA=128
h=(t==51); top=h.copy(); top[:,:,:ZPA]=False
lab,k=ndi.label(top); sz=np.bincount(lab.ravel()); sz[0]=0; pa=lab==sz.argmax()
other=ndi.binary_dilation(np.isin(t,[52,53,61,62,59,60,54]),iterations=1)|(h&~pa)
cand=(sm>200)&~other&(t==0)
g=pa.copy()
for i in range(14): g=(ndi.binary_dilation(g)&cand)|pa
g=ndi.binary_opening(g,iterations=1)|pa
lab,k=ndi.label(g); g=lab==lab[pa][0]
out[g]=1; print('PA ml',g.sum()/1000,'seed',pa.sum()/1000)
# --- aorta
ao=t==52; zsplit=None
for z in range(150,ao.shape[2]):
    lab,k=ndi.label(ao[:,:,z]); sz=np.bincount(lab.ravel())[1:]
    if (sz>30).sum()==1 and ao[:,:,z].sum()>900: zsplit=z; break
print('arch starts z',zsplit)
ys=np.arange(ao.shape[1])[None,:,None]
arch=ao.copy(); arch[:,:,:zsplit]=False
low=ao&~arch
lab,k=ndi.label(low); 
for i in range(1,k+1):
    m=lab==i; cy=np.where(m)[1].mean(); out[m]=2 if cy<145 else 4
out[arch]=3
print('asc',(out==2).sum()/1000,'arch',(out==3).sum()/1000,'desc',(out==4).sum()/1000)
# --- azygos: follow the small vein on the right front of the vertebral bodies slice by slice, then grow the arch towards the SVC
vert=(t>=30)&(t<=45); svc=t==62
block=vert|np.isin(t,[52,15,16,51,53])|ndi.binary_dilation(lung,iterations=1)|((t>=92)&(t<=117))
cand=(sm>72)&(sm<230)&~block
def track(z0,c0,zs):
    c=np.array(c0,float); res={}; miss=0
    for z in zs:
        lab,k=ndi.label(cand[:,:,z]); 
        if k==0: continue
        xx,yy=np.mgrid[:lab.shape[0],:lab.shape[1]]; disc=((xx-c[0])**2+(yy-c[1])**2)<=5.5**2
        ids=np.unique(lab[disc]); ids=ids[ids>0]
        if len(ids)==0:
            miss+=1
            if miss>6: break
            continue
        m=np.isin(lab,ids)&(((xx-c[0])**2+(yy-c[1])**2)<=6.5**2)
        # keep the piece under the previous centre if several
        l2,k2=ndi.label(m); 
        if k2>1:
            d=[((np.array(np.where(l2==i)).mean(1)-c)**2).sum() for i in range(1,k2+1)]; m=l2==(int(np.argmin(d))+1)
        nc=np.array(np.where(m)).mean(1) if m.any() else c+99
        if m.sum()<4 or ((nc-c)**2).sum()>9:
            miss+=1
            if miss>6: break
            continue
        miss=0; c=nc; res[z]=(m,c.copy())
    return res
Z0,C0=100,(162,191)
up=track(Z0,C0,range(Z0,215)); dn=track(Z0,C0,range(Z0-1,5,-1))
az=np.zeros(ct.shape,bool)
for r in (up,dn):
    for z,(m,c) in r.items(): az[:,:,z]|=m
ztop=max(up); ctop=up[ztop][1]; print('azygos tracked z',min(dn) if dn else Z0,ztop,'top centre',ctop)
# arch
sv=np.array(np.where(svc[:,:,ztop-5:ztop+25])).mean(1)
cand2=(sm>72)&(sm<600)&~np.isin(t,[52,15,16,51,53,54,59,60])&~vert&~ndi.binary_dilation(lung,iterations=1)
cand2[:,:,:ztop-6]=False; cand2[:,:,ztop+22:]=False
cand2[int(max(ctop[0],sv[0])+8):]=False            # stay on the patient's right of the spine/trachea line
g=az&cand2; g[:,:,:ztop-6]=False
seed=g.copy()
for i in range(70):
    n=(ndi.binary_dilation(g)&cand2)
    hit=n&svc
    if hit.any(): print('reached SVC after',i); g=n; break
    g=n
archv=ndi.binary_opening(g&~svc,iterations=1)
lab,k=ndi.label(archv|az); az2=lab==lab[int(C0[0]),int(C0[1]),Z0] if lab[int(C0[0]),int(C0[1]),Z0] else az
ids=np.unique(lab[az]); az2=np.isin(lab,ids[ids>0])
out[az2&(out==0)&~svc]=5; print('azygos ml',(out==5).sum()/1000)
nib.save(nib.Nifti1Image(out,im.affine),f'{W}/seg/w_vessels.nii.gz')
