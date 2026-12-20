"""Write the site files for `brain` (CPTAC-LUAD C3L-01330). Grid is RAS, x fastest, 0.8 mm cubes."""
import json,gzip,base64,numpy as np,nibabel as nib,sys,os
from scipy import ndimage as ndi
G='/root/w/g2/'; OUT='/root/w/out/'; ID='brain'; SP=0.8
keep=np.load(G+'keep.npy'); L=np.asarray(nib.load(G+'labels.nii.gz').dataobj).astype(np.uint8)
t1c=np.asarray(nib.load(G+'t1c.nii.gz').dataobj).astype(np.float32)
sm=ndi.gaussian_filter(t1c,2); body=sm>np.percentile(sm,99)*0.12
lab,k=ndi.label(body); s=ndi.sum(body,lab,range(1,k+1)); body=lab==(np.argmax(s)+1)
body=ndi.binary_dilation(body,iterations=3)
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
body&=keep
idx=np.argwhere(body); lo=idx.min(0); hi=idx.max(0)+1
lo[2]=max(lo[2],30)                                    # start about the level of C1
cr=tuple(slice(l,h) for l,h in zip(lo,hi)); print('crop',lo,hi,[h-l for l,h in zip(lo,hi)])
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([SP,SP,SP,1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms((SP,SP,SP))
    return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
PH=[('T1','t1',99.7,1.0),('T1 + contrast','t1c',99.6,1.0),('T2','t2',99.6,0.8),('FLAIR','flair',99.7,0.9)]
files=[]; tot=0
for name,src,p,gm in PH:
    a=np.asarray(nib.load(G+src+'.nii.gz').dataobj).astype(np.float32)
    a=np.where(body,a,0)[cr]
    hi_=np.percentile(a[a>0],p); u=np.clip(a/hi_,0,1)**gm*255
    q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)   # 64 grey levels
    s_=b64(q); fn=f'{ID}_{src}_part00.txt'; open(OUT+fn,'w').write(s_); files.append(fn); tot+=len(s_)
    nib.save(nib.Nifti1Image(q,np.diag([SP,SP,SP,1.0])),G+f'out_{src}.nii.gz')
    print(name,fn,'%.1f MB'%(len(s_)/1e6),q.shape)
sg=L[cr].copy(); sg[~body[cr]]=0
s_=b64(sg); open(OUT+f'{ID}_seg.b64.txt','w').write(s_); tot+=len(s_); print('total %.1f MB'%(tot/1e6))
nib.save(nib.Nifti1Image(sg,np.diag([SP,SP,SP,1.0])),G+'out_seg.nii.gz')
COL={'optic':'#facc15','lens':'#fde68a','eye':'#f0abfc','pituitary':'#f472b6','pituitary_stalk':'#f9a8d4','hypothalamus':'#c084fc','mammillary':'#c084fc','fornix':'#e9d5ff','pineal':'#a78bfa',
     'brainstem':'#4ade80','hippocampus':'#fb923c','amygdala':'#f97316','thalamus':'#fdba74','caudate':'#fcd34d','putamen':'#fbbf24','globus':'#d97706','cerebellum':'#86efac',
     'lateral_ventricle':'#38bdf8','third_ventricle':'#38bdf8','fourth_ventricle':'#38bdf8','corpus':'#e5e7eb'}
LAB=json.load(open(G+'labels.json')); out=[]
for l in LAB:
    pts=np.argwhere(sg==l['id'])
    if len(pts)==0: print('EMPTY',l['key']); continue
    cen=pts.mean(0); pt=pts[np.argmin(((pts-cen)**2).sum(1))]
    d=dict(id=l['id'],key=l['key'],name=l['name'],cat=l['cat'],f=[round((pt[j]+0.5)/sg.shape[j],4) for j in range(3)],tier=l['tier'])
    c=[v for k,v in COL.items() if l['key'].startswith(k)]
    if c: d['c']=c[0]
    out.append(d)
json.dump(out,open(OUT+f'{ID}_labels.json','w'))
case={"ct":[files[1]],"seg":[f"{ID}_seg.b64.txt"],"phases":[{"ct":[f],"seg":[f"{ID}_seg.b64.txt"]} for f in files],"labels":f"{ID}_labels.json","dims":list(map(int,sg.shape)),"mm":SP,"fig":[2,22],"mr":True}
json.dump(case,open(OUT+f'{ID}_case.json','w')); print(case['dims'],len(out),'labels')
