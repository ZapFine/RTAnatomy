"""Draft pectoralis minor for `breast`: muscle-density tissue sandwiched between the back of pectoralis major and the rib cage
(ribs, serratus anterior, or 4 mm in front of the lung). Largest piece on each side. 1 = right, 2 = left."""
import numpy as np, nibabel as nib, sys
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
W='/root/w'; T={v:k for k,v in class_map['total'].items()}; A={v:k for k,v in class_map['abdominal_muscles'].items()}
Lw=lambda n: np.asarray(nib.load(f'{W}/seg/w_{n}.nii.gz').dataobj)
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj); t=Lw('total'); a=Lw('abdominal_muscles'); hm=Lw('headneck_muscles')
g=ndi.gaussian_filter(ct.astype(np.float32),0.8)
musc=(g>10)&(g<110)&(t==0)&(a==0)&(hm==0)
out=np.zeros(ct.shape,np.uint8); ny=ct.shape[1]; yy=np.arange(ny)[None,:,None]
lung=np.isin(t,[T[n] for n in T if n.startswith('lung_')])
for side,sd in enumerate(('right','left')):
    pm=a==A[f'pectoralis_major_{sd}']
    wall=np.isin(t,[T[f'rib_{sd}_{i}'] for i in range(1,13)]+[T['costal_cartilages'],T['sternum'],T[f'clavicula_{sd}'],T[f'scapula_{sd}'],T[f'humerus_{sd}']])|(a==A[f'serratus_anterior_{sd}'])|ndi.binary_dilation(lung,np.ones((1,9,1),bool))
    has=pm.any(1); yb=np.where(has,ny-1-pm[:,::-1].argmax(1),ny)          # back surface of pectoralis major in each front-to-back column
    behind=yy>yb[:,None,:]
    w2=wall&behind; hw=w2.any(1); yw=np.where(hw,w2.argmax(1),0)            # first chest wall voxel behind it
    zone=behind&(yy<yw[:,None,:])&((yw-yb)[:,None,:]<60)
    m=ndi.binary_opening(musc&zone,ndi.generate_binary_structure(3,1))
    lab,k=ndi.label(m); cnt=np.bincount(lab.ravel()); cnt[0]=0
    c=lab==cnt.argmax(); c=ndi.binary_dilation(c,ndi.generate_binary_structure(3,1),iterations=2,mask=musc&zone)
    z=np.where(c.any((0,1)))[0]; x=np.where(c.any((1,2)))[0]; print(sd,'ml',c.sum()/1000,'z',z.min(),z.max(),'x',x.min(),x.max(),'next',np.sort(cnt)[-4:-1])
    out[c]=side+1
nib.save(nib.Nifti1Image(out,im.affine),f'{W}/seg/w_pecmin.nii.gz')
# ---- second pass: grow both pectoral muscles through unlabelled muscle-density tissue, after eroding it to cut thin bridges
import sys
ER=int(sys.argv[1]) if len(sys.argv)>1 else 1; NMAJ=int(sys.argv[2]) if len(sys.argv)>2 else 45; NMIN=int(sys.argv[3]) if len(sys.argv)>3 else 60; ZC=int(sys.argv[4]) if len(sys.argv)>4 else 22
s6=ndi.generate_binary_structure(3,1)
neck=Lw('headneck_muscles')>0
free=(g>10)&(g<110)&(t==0)&(a==0)&~neck
core=ndi.binary_erosion(free,s6,iterations=ER)
res=np.zeros(ct.shape,np.uint8)   # 1,2 = pectoralis minor R,L ; 3,4 = extra pectoralis major R,L
xmid=ct.shape[0]//2; xx=np.arange(ct.shape[0])[:,None,None]
for side,sd in enumerate(('right','left')):
    half=(xx<xmid) if side==0 else (xx>=xmid)
    seedmin=ndi.binary_erosion(out==side+1,s6)|((out==side+1)&core)
    pm=a==A[f'pectoralis_major_{sd}']
    # pectoralis minor first (so the major cannot take it), then the major from its own label
    zcap=np.where((out==side+1).any((0,1)))[0].max()+ZC; zz=np.arange(ct.shape[2])[None,None,:]
    core2=ndi.binary_erosion(free,s6,iterations=ER+1)&(zz<=zcap)
    mn=ndi.binary_dilation(seedmin&core2,s6,iterations=NMIN,mask=core2&half)
    mn=ndi.binary_dilation(mn,s6,iterations=ER+2,mask=free&half&(zz<=zcap))|(out==side+1)
    has=pm.any(1); yb=np.where(has,ny-1-pm[:,::-1].argmax(1),ny); deep=yy>(yb[:,None,:]+5)   # more than 5 mm behind the labelled muscle: not pectoralis major
    seedmaj=ndi.binary_dilation(pm,s6,iterations=2)&core&~mn&~deep
    mj=ndi.binary_dilation(seedmaj,s6,iterations=NMAJ,mask=core&half&~mn&~deep)
    mj=ndi.binary_dilation(mj,s6,iterations=ER+1,mask=free&half&~mn&~deep)
    # keep the solid part of the major only: opening removes thin rims round bones, then the piece joined to the label
    whole=ndi.binary_opening(pm|mj,s6,iterations=2); lab,k=ndi.label(whole); cnt=np.bincount(lab.ravel()); cnt[0]=0
    whole=ndi.binary_dilation(lab==cnt.argmax(),s6,iterations=2,mask=pm|mj); mj=whole&~pm
    res[mn]=side+1; res[mj&~mn]=side+3
    for nm,c in (('minor',mn),('major extra',mj)):
        z=np.where(c.any((0,1)))[0]; x=np.where(c.any((1,2)))[0]; print(sd,nm,'ml',round(c.sum()/1000,1),'z',z.min(),z.max(),'x',x.min(),x.max())
nib.save(nib.Nifti1Image(res,im.affine),f'{W}/seg/w_pecmin.nii.gz')
