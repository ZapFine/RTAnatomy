"""Site files for `gmri` (CMB-CRC MSB-06236). Grid: frame of the axial T2 (tilted 19 deg), RAS order, x fastest, 0.75 mm cubes."""
import json,gzip,base64,numpy as np,nibabel as nib
from scipy import ndimage as ndi
ID='gmri'; OUT='/root/w/out/'; SP=0.75
ok=np.load('g/o_ax_ok_0.75.npy')
S0=np.asarray(nib.load('g/seg_ax.nii.gz').dataobj); LAB=json.load(open('g/labels_ax.json'))
# smooth each label a little, keep the strongest
best=np.zeros(S0.shape,np.float32); S=np.zeros(S0.shape,np.uint8)
for i in range(1,len(LAB)+1):
    m=ndi.gaussian_filter((S0==i).astype(np.float32),(1.0,1.0,0.7))
    w=(m>0.5)&(m>best); S[w]=i; best=np.maximum(best,np.where(m>0.5,m,0))
for i in range(1,8):
    if i==7: continue
    m=S==i; lab,k=ndi.label(m)
    if k>1:
        sz=ndi.sum(m,lab,range(1,k+1)); S[m&(lab!=np.argmax(sz)+1)]=0
t2=nib.load('g/o_ax_0.75.nii.gz').get_fdata().astype(np.float32)
body=ndi.gaussian_filter(t2,2)>np.percentile(t2[ok],40)*0.25
body=ndi.binary_opening(body,iterations=2); lab,k=ndi.label(body); sz=ndi.sum(body,lab,range(1,k+1)); body=lab==(np.argmax(sz)+1)
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
keep=ok&ndi.binary_dilation(body,iterations=2)
# crop: slices with most of the slice covered
zc=np.where(ok.mean((0,1))>0.75)[0]; idx=np.argwhere(keep[:,:,zc[0]:zc[-1]+1]); lo=idx.min(0); hi=idx.max(0)+1; lo[2]+=zc[0]; hi[2]+=zc[0]
cr=tuple(slice(l,h) for l,h in zip(lo,hi)); print('crop',lo,hi,[h-l for l,h in zip(lo,hi)])
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([SP,SP,SP,1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms((SP,SP,SP))
    return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
PH=[('T2','t2','ax',99.6,0.85),('ADC','adc','adc',99.5,1.0),('DWI (b 800)','dwi','b800',99.7,0.8)]
files=[]; tot=0
for name,fid,src,p,gm in PH:
    a=nib.load(f'g/o_{src}_0.75.nii.gz').get_fdata().astype(np.float32); a=np.where(keep,a,0)[cr]
    hi_=np.percentile(a[a>0],p); u=np.clip(a/hi_,0,1)**gm*255
    q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)
    s_=b64(q); fn=f'{ID}_{fid}_part00.txt'; open(OUT+fn,'w').write(s_); files.append(fn); tot+=len(s_)
    nib.save(nib.Nifti1Image(q,np.diag([SP,SP,SP,1.0])),f'g/out_{fid}.nii.gz'); print(name,fn,'%.1f MB'%(len(s_)/1e6),q.shape)
sg=S[cr].copy(); sg[~keep[cr]]=0
s_=b64(sg); open(OUT+f'{ID}_seg.b64.txt','w').write(s_); tot+=len(s_); print('total %.1f MB'%(tot/1e6))
nib.save(nib.Nifti1Image(sg,np.diag([SP,SP,SP,1.0])),'g/out_seg.nii.gz')
out=[]
for i,(key,name,cat,tier,col) in enumerate(LAB,1):
    pts=np.argwhere(sg==i)
    if len(pts)==0: print('EMPTY',key); continue
    cen=pts.mean(0); pt=pts[np.argmin(((pts-cen)**2).sum(1))]
    d=dict(id=i,key=key,name=name,cat=cat,f=[round((pt[j]+0.5)/sg.shape[j],4) for j in range(3)],tier=tier)
    if col: d['c']=col
    out.append(d)
json.dump(out,open(OUT+f'{ID}_labels.json','w'))
case={"ct":[files[0]],"seg":[f"{ID}_seg.b64.txt"],"phases":[{"ct":[f],"seg":[f"{ID}_seg.b64.txt"]} for f in files],"labels":f"{ID}_labels.json","dims":list(map(int,sg.shape)),"mm":SP,"fig":[2,22],"mr":True}
json.dump(case,open(OUT+f'{ID}_case.json','w')); print(case['dims'],len(out),'labels')
