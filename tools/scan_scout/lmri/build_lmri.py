"""Label map for the new lmri (CMB-LCA MSB-05756) on the common grid (0.75 x 0.55 x 0.6 mm, x to patient right).
Outlines come from TotalSegmentator MRI run twice: on the axial T2 (sharp in the axial plane, sacrum to L1) and on the sagittal T2
(whole length, middle 80 mm only). The axial result is used wherever the axial slices exist, the sagittal result elsewhere.
CSF, cord and roots are split by signal: CSF is bright on T2 and dark on T1 (fat is bright on both)."""
import nibabel as nib, numpy as np, json, os
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
C='/root/w/lm/'; L=lambda p: np.asarray(nib.load(C+p).dataobj)
ref=nib.load(C+'t2.nii.gz'); SP=np.array([0.75,0.55,0.6]); shp=ref.shape
def big(m,n=1):
    lab,k=ndi.label(m)
    if k<=n: return m
    s=ndi.sum(m,lab,range(1,k+1)); keep=np.argsort(s)[::-1][:n]+1; return np.isin(lab,keep)
def ball(mm): 
    r=[int(np.ceil(mm/s)) for s in SP]; g=np.ogrid[-r[0]:r[0]+1,-r[1]:r[1]+1,-r[2]:r[2]+1]
    return ((g[0]*SP[0])**2+(g[1]*SP[1])**2+(g[2]*SP[2])**2)<=mm*mm
t2a=L('axt2.nii.gz'); t1a=L('axt1.nii.gz'); t2s=L('t2.nii.gz'); t1s=L('t1.nii.gz')
covA=ndi.binary_erosion(ndi.binary_fill_holes(t2a>0),ball(2.5))          # where the axial slices exist (a little inside their edge)
covS=t2s>0
V=['T11','T12','L1','L2','L3','L4','L5']
keys=['spinal_cord','conus','cauda_equina','thecal_sac']+['vertebrae_'+v for v in V]+['sacrum','disc_L5_S1','disc_L4_L5','disc_L3_L4','disc_L2_L3','disc_L1_L2','disc_T12_L1','disc_T11_T12',
      'iliopsoas_right','iliopsoas_left','autochthon_right','autochthon_left','aorta','inferior_vena_cava','kidney_right','kidney_left']
kid={k:i+1 for i,k in enumerate(keys)}
def pick(nameA,nameS):
    """axial-based mask inside the axial cover, sagittal-based mask outside it"""
    a=L(nameA)>0 if os.path.exists(C+nameA) else np.zeros(shp,bool); s=L(nameS)>0 if os.path.exists(C+nameS) else np.zeros(shp,bool)
    return (a&covA)|(s&~covA)
# 1. bones, muscles, vessels, kidneys: smooth each mask a little and let the strongest win
names=[('vertebrae_'+v,f'ts_vert_ax/vertebrae_{v}.nii.gz',f'ts_vert/vertebrae_{v}.nii.gz') for v in V]+[('sacrum','ts_vert_ax/sacrum.nii.gz','ts_vert/sacrum.nii.gz'),('disc','ts_total_ax/intervertebral_discs.nii.gz','ts_total_sag/intervertebral_discs.nii.gz')]
names+=[(k,f'ts_total_ax/{k}.nii.gz',f'ts_total_sag/{k}.nii.gz') for k in ['iliopsoas_right','iliopsoas_left','autochthon_right','autochthon_left','aorta','inferior_vena_cava','kidney_right','kidney_left']]
best=np.full(shp,0.5,np.float32); idx=np.zeros(shp,np.uint8); tmp={}
for i,(k,fa,fs) in enumerate(names):
    m=pick(fa,fs)
    if not m.any(): print('empty',k); continue
    if k!='disc': m=big(m, 1 if k.startswith(('vert','sacr','aorta','inferior')) else 2)
    p=np.argwhere(m); lo=np.maximum(p.min(0)-6,0); hi=np.minimum(p.max(0)+7,shp); sl=tuple(slice(a,b) for a,b in zip(lo,hi))
    g=ndi.gaussian_filter(m[sl].astype(np.float32),0.9/SP)
    w=g>best[sl]; best[sl][w]=g[w]; idx[sl][w]=i+1
del best
out=np.zeros(shp,np.uint8); vert=np.zeros(shp,np.uint8)
for i,(k,_,_) in enumerate(names):
    m=idx==i+1
    if k.startswith('vertebrae_'): vert[m]=V.index(k[10:])+1
    elif k=='sacrum': vert[m]=len(V)+1
    if k!='disc': out[m]=kid[k]
# kidneys: only the part inside the picture is outlined; drop crumbs
for k in ['kidney_right','kidney_left']:
    m=out==kid[k]
    if m.sum()*SP.prod()<8000: out[m]=0; print(k,'dropped: under 8 ml in the field')
# 2. discs named by the two bones each piece touches
VN=V+['S1']; d=idx==len(V)+2; lab,k=ndi.label(d)
for j in range(1,k+1):
    m=lab==j
    if m.sum()<3000: continue
    p=np.argwhere(m); lo=np.maximum(p.min(0)-8,0); hi=np.minimum(p.max(0)+9,shp); sl=tuple(slice(a,b) for a,b in zip(lo,hi))
    sh=ndi.binary_dilation(m[sl],ball(3.0))&~m[sl]; c=np.bincount(vert[sl][sh],minlength=len(VN)+1)[1:]; top=np.argsort(c)[::-1][:2]
    if c[top[1]]==0: print('disc piece touches one bone only',j,int(m.sum()),VN[top[0]]); continue
    a,b=sorted(top)
    if b-a!=1: print('odd disc',j,VN[a],VN[b]); continue
    key=f'disc_{VN[a]}_{VN[b]}'; out[m]=kid[key]
# 3. thecal sac, cord and roots by signal
def sac_from(t2,t1,canal,cov,tag):
    near=ndi.binary_dilation(canal,ball(2.5))&cov&(vert==0)&(idx!=len(V)+2)
    th2=threshold_otsu(t2[near]); v1=t1[near&(t2>th2)]; th1=threshold_otsu(v1)       # bright on T2: CSF (dark on T1) or fat (bright on T1)
    print(tag,'T2 split',round(float(th2)),'T1 fat split',round(float(th1)))
    csf=near&(t2>th2)&(ndi.gaussian_filter(t1,0.6/SP)<th1)
    csf=ndi.binary_opening(csf,np.ones((2,2,1),bool))
    sac=ndi.binary_closing(csf,ball(1.6))
    for z in range(shp[2]):
        if sac[:,:,z].any(): sac[:,:,z]=ndi.binary_fill_holes(sac[:,:,z])
    # where there is little CSF (a narrow level) fall back on the core of the canal outline, without fat
    core=ndi.binary_erosion(canal,ball(1.2))&cov&(ndi.gaussian_filter(t1,0.6/SP)<th1)
    sac=big((sac|core)&near)
    dark=sac&(ndi.gaussian_filter(t2,0.35/SP)<th2)
    return sac,dark,th2
canA=L('ts_total_ax/spinal_cord.nii.gz')>0; canS=L('ts_total_sag/spinal_cord.nii.gz')>0
sacA,darkA,thA=sac_from(t2a,t1a,canA,covA,'axial'); sacS,darkS,thS=sac_from(t2s,t1s,canS,covS&~covA,'sagittal')
sac=(sacA&covA)|(sacS&~covA); dark=(darkA&covA)|(darkS&~covA)
sac=big(ndi.binary_closing(sac,ball(1.2))); dark&=sac
# conus tip: going down the sagittal T2, where the dark tissue in the sac thins to under 40% of the cord above
dS=sacS_full=None
sacF,darkF,_=sac_from(t2s,t1s,canS,covS,'sagittal, whole length')
area=np.array([ndi.binary_opening(darkF[:,:,z],np.ones((3,5),bool)).sum()*SP[0]*SP[1] for z in range(shp[2])])
sm=ndi.uniform_filter1d(area.astype(float),9); top=np.median(sm[440:470]); print('cord area at the top mm2',round(float(top),1))
ztip=max(z for z in range(330,440) if sm[z]<0.4*top); print('conus tip z',ztip,'area profile 360..460 step 10',np.round(sm[360:461:10]))
json.dump({'ztip':int(ztip)},open(C+'ztip.json','w'))
np.save(C+'sac.npy',sac); np.save(C+'dark.npy',dark); nib.save(nib.Nifti1Image(out,ref.affine),C+'labels_ts.nii.gz'); np.save(C+'vert.npy',vert); json.dump(kid,open(C+'kid.json','w'))
cnt=np.bincount(out.ravel(),minlength=len(keys)+1)
for k_,i in kid.items(): print(k_,i,cnt[i])
