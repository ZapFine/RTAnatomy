"""Write the site files for `pmri` (Prostate-MRI-US-Biopsy-0486). Native grid 0.664 x 0.664 x 1.5 mm, slices 6+ kept, z resampled to 0.75 mm."""
import json,gzip,base64,numpy as np,nibabel as nib
from scipy import ndimage as ndi
ID='pmri'; OUT='/root/w/out/'; Z0=6; F=2
T=nib.load('nii/Prostate-MRI-US-Biopsy-0486.nii.gz'); t2=np.asarray(T.dataobj).astype(np.float32)[:,:,Z0:]
seg=np.asarray(nib.load('seg_native.nii.gz').dataobj)[:,:,Z0:]; LAB=json.load(open('labels_native.json'))
nz=(t2.shape[2]-1)*F+1; zq=np.arange(nz)/F
SP=(0.664,0.664,0.75)
def upz(v,order=3): return ndi.map_coordinates(v,np.meshgrid(np.arange(v.shape[0]),np.arange(v.shape[1]),zq,indexing='ij'),order=order,mode='nearest')
T2=np.clip(upz(t2),0,None)
# labels: smooth each mask along z, pick the strongest
best=np.zeros(T2.shape,np.float32); S=np.zeros(T2.shape,np.uint8)
for l in LAB:
    m=upz((seg==l['id']).astype(np.float32),1); m=ndi.gaussian_filter(m,(0.6,0.6,0.8))
    w=(m>0.5)&(m>best); S[w]=l['id']; best=np.maximum(best,np.where(m>0.5,m,0))
# diffusion: same scanner frame, resample by the affines
A=T.affine.copy(); A[2,3]+=Z0*1.5; A[:3,2]=A[:3,2]/F
def resamp(f):
    D=nib.load(f); d=np.asarray(D.dataobj).astype(np.float32)
    M=np.linalg.inv(D.affine)@A
    g=np.stack(np.meshgrid(*[np.arange(n) for n in T2.shape],indexing='ij'),0).reshape(3,-1)
    c=M[:3,:3]@g+M[:3,3:]
    out=ndi.map_coordinates(d,c,order=1,mode='constant',cval=0).reshape(T2.shape)
    inside=ndi.map_coordinates(np.ones_like(d),c,order=0,mode='constant',cval=0).reshape(T2.shape)
    return np.clip(out,0,None),inside>0
adc,ina=resamp('nii/dwi_640527.nii.gz'); dwi,ind=resamp('nii/dwi_960567.nii.gz')
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*SP,1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms(SP)
    return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
def q8(a,p,gm,mask=None):
    v=a[a>0] if mask is None else a[mask&(a>0)]
    u=np.clip(a/np.percentile(v,p),0,1)**gm*255
    return np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)
PH=[('T2','t2',q8(T2,99.6,0.85)),('ADC','adc',q8(adc,99.5,1.0,ina)),('DWI (b 1400)','dwi',q8(dwi,99.7,0.8,ind))]
files=[]; tot=0
for name,src,q in PH:
    s_=b64(q); fn=f'{ID}_{src}_part00.txt'; open(OUT+fn,'w').write(s_); files.append(fn); tot+=len(s_)
    nib.save(nib.Nifti1Image(q,np.diag([*SP,1.0])),f'/root/w/out_{src}.nii.gz'); print(name,'%.1f MB'%(len(s_)/1e6),q.shape)
s_=b64(S); open(OUT+f'{ID}_seg.b64.txt','w').write(s_); tot+=len(s_); print('total %.1f MB'%(tot/1e6))
nib.save(nib.Nifti1Image(S,np.diag([*SP,1.0])),'/root/w/out_seg.nii.gz')
COL={'prostate_pz':'#f472b6','prostate_tz':'#60a5fa','seminal':'#facc15','urinary':'#fde68a','rectum':'#a16207','anal':'#fb923c'}
out=[]
for l in LAB:
    pts=np.argwhere(S==l['id'])
    if len(pts)==0: print('EMPTY',l['key']); continue
    cen=pts.mean(0); pt=pts[np.argmin(((pts-cen)**2).sum(1))]
    d=dict(id=l['id'],key=l['key'],name=l['name'],cat=l['cat'],f=[round((pt[j]+0.5)/S.shape[j],4) for j in range(3)],tier=l['tier'])
    c=[v for k,v in COL.items() if l['key'].startswith(k)]
    if c: d['c']=c[0]
    out.append(d)
json.dump(out,open(OUT+f'{ID}_labels.json','w'))
case={"ct":[files[0]],"seg":[f"{ID}_seg.b64.txt"],"phases":[{"ct":[f],"seg":[f"{ID}_seg.b64.txt"]} for f in files],"labels":f"{ID}_labels.json","dims":list(map(int,S.shape)),"fig":[2,22],"mr":True}
json.dump(case,open(OUT+f'{ID}_case.json','w')); print(case['dims'],len(out),'labels')
