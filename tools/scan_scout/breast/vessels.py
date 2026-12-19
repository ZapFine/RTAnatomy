"""Draft vessel outlines for `breast` on the 1 mm working grid, traced by density from TotalSegmentator seeds:
1 = internal mammary vessels right, 2 = left, 3 = axillary vessels right, 4 = left, 5 = subclavian vein right, 6 = left."""
import numpy as np, nibabel as nib, sys
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
W='/root/w'; IMD=float(sys.argv[1]) if len(sys.argv)>1 else 75; VT=float(sys.argv[2]) if len(sys.argv)>2 else 88; IMZ=int(sys.argv[3]) if len(sys.argv)>3 else 25; T={v:k for k,v in class_map['total'].items()}
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj).astype(np.int16); t=np.asarray(nib.load(f'{W}/seg/w_total.nii.gz').dataobj)
sm=ndi.uniform_filter(ct.astype(np.float32),3)
def L(*names): return np.isin(t,[T[n] for n in names])
bones=[n for n in T if n.startswith(('rib_','vertebrae_','clavicula','scapula','humerus','sternum'))]
bone=ndi.binary_dilation(L(*bones),iterations=2)|ndi.binary_dilation(ct>330,iterations=1)
cart=ndi.binary_dilation(L('costal_cartilages'),iterations=1)
xx,yy,zz=np.meshgrid(*[np.arange(n) for n in ct.shape],indexing='ij',sparse=True)
out=np.zeros(ct.shape,np.uint8)
# ---- internal mammary vessels: small bright dots behind the costal cartilages, within 32 mm of the sternum edge
st=L('sternum'); lung=L('lung_upper_lobe_left','lung_lower_lobe_left','lung_upper_lobe_right','lung_middle_lobe_right','lung_lower_lobe_right')
zs=np.where(st.any((0,1)))[0]; z0,z1=zs.min(),zs.max(); cxs=np.where(st.any((1,2)))[0]; cx=(cxs.min()+cxs.max())/2
r1=np.where(L('rib_left_1','rib_right_1').any((0,1)))[0]
front=L('sternum','costal_cartilages')|np.isin(t,[T[n] for n in T if n.startswith('rib_')])
# anterior chest wall plate: first bone/cartilage voxel met from the front, per column, smoothed
has=front.any(1); yfirst=np.where(has,front.argmax(1),0).astype(np.float32)
ylast=np.where(has,front.shape[1]-1-front[:,::-1].argmax(1),0)
strip=np.zeros(ct.shape,bool)
for z in range(z0,min(z1,r1.max())+1):
    sx=np.where(st[:,:,z].any(1))[0]
    if sx.size==0: continue
    ys=np.where(st[:,:,z].any(0))[0]; yb=ys.max()   # back of sternum
    for side,(a,b) in enumerate(((sx.min()-32,sx.min()+2),(sx.max()-1,sx.max()+33))):
        strip[a:b,ys.min()+2:yb+14,z]=True
g1=ndi.gaussian_filter(ct.astype(np.float32),(0.7,0.7,0.7))
ring=(ndi.uniform_filter(g1,(11,11,1))*121-ndi.uniform_filter(g1,(5,5,1))*25)/96
cand=(g1>25)&(g1-ring>IMD)&(ct<330)&strip&~bone&~cart&(t==0)
cz=ndi.binary_closing(cand,np.ones((1,1,7),bool))|cand
lab,k=ndi.label(cz,np.ones((3,3,3)))
sl=ndi.find_objects(lab); cnt=np.bincount(lab.ravel())
for i,s in enumerate(sl,1):
    dz=s[2].stop-s[2].start
    if dz>=IMZ and cnt[i]/dz<60:
        m=lab[s]==i; side=1 if (s[0].start+s[0].stop)/2<cx else 2
        out[s][m]=side
print('IM right',(out==1).sum(),'left',(out==2).sum())
# ---- subclavian vein and axillary vessels: bright tubes grown from the brachiocephalic veins and subclavian arteries
TC=np.asarray(nib.load(f'{W}/seg/w_trunk_cavities.nii.gz').dataobj)
other=(t>0)&~L('subclavian_artery_left','subclavian_artery_right','brachiocephalic_vein_left','brachiocephalic_vein_right')
try:
    B=np.asarray(nib.load(f'{W}/seg/w_headneck_bones_vessels.nii.gz').dataobj); BI={v:k for k,v in class_map['headneck_bones_vessels'].items()}
    ijv=np.isin(B,[BI['internal_jugular_vein_right'],BI['internal_jugular_vein_left']])
except Exception: ijv=np.zeros(ct.shape,bool)
g2=ndi.gaussian_filter(ct.astype(np.float32),1.0)
V=(g2>VT)&~np.isin(TC,[2,3,4])&~bone&~cart&~other&~ijv&(out==0)
for side,(sa,bv,rib) in enumerate((('subclavian_artery_right','brachiocephalic_vein_right','rib_right_1'),('subclavian_artery_left','brachiocephalic_vein_left','rib_left_1'))):
    half=(xx<cx) if side==0 else (xx>=cx)
    seed=ndi.binary_dilation(L(sa,bv),iterations=2)&half
    rz=np.where(L(rib).any((0,1)))[0]
    region=half&(zz>rz.min()-70)
    g=ndi.binary_propagation(seed&V&region,mask=V&region,structure=np.ones((3,3,3)))&~L(sa,bv)
    g=ndi.binary_opening(g,ndi.generate_binary_structure(3,1))
    lab,k=ndi.label(g,np.ones((3,3,3))); c=np.bincount(lab.ravel()); c[0]=0
    g=np.isin(lab,np.where(c>150)[0])
    rx=np.where(L(rib).any((1,2)))[0]; edge=rx.min() if side==0 else rx.max()   # outer border of the first rib
    lat=(xx<edge) if side==0 else (xx>edge)
    out[g&lat]=3+side; out[g&~lat]=5+side
    print(('right','left')[side],'axillary',(g&lat).sum(),'medial',(g&~lat).sum(),'edge x',edge)
nib.save(nib.Nifti1Image(V.astype(np.uint8),im.affine),f'{W}/seg/w_V.nii.gz')
nib.save(nib.Nifti1Image(out,im.affine),f'{W}/seg/w_vessels.nii.gz')
