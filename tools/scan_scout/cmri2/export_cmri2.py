"""Write the site files for the new cmri2 (CMB-BRCA MSB-01896). Grid is already in the viewer's order (x to patient right... RAS array, x fastest)."""
import json, gzip, base64, numpy as np, nibabel as nib, sys
from scipy import ndimage as ndi
C='/root/w/cm/'; SITE='/home/claude/rtanatomy/site/'; OUT=sys.argv[1] if len(sys.argv)>1 else '/root/w/out/'
import os; os.makedirs(OUT,exist_ok=True)
pix=(0.7,0.45,0.45)
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*pix,1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
# name, source, percentile mapped to white, gamma
PH=[('Sag T2','t2',99.7,0.75),('Sag T1','t1',99.8,1.0),('Sag STIR','stir',99.7,0.75),('T1 + contrast','t1c',99.8,0.9),('Axial T2','axt2',99.7,0.75),('Axial T1','axt1',99.8,1.0),('3D T2','t2_3d',99.8,0.7)]
files=[]; tot=0
for name,src,p,g in PH:
    a=np.asarray(nib.load(C+src+'.nii.gz').dataobj).astype(np.float32)
    hi=np.percentile(a[a>0],p); u=np.clip(a/hi,0,1)**g*255
    # blank the noise outside the body
    sm=ndi.gaussian_filter(u,(2,3,3)); body=sm>(9 if g<1 else 7)
    lab,k=ndi.label(body); s=ndi.sum(body,lab,range(1,k+1)); body=np.isin(lab,[i+1 for i in range(k) if s[i]>20000])
    body=ndi.binary_dilation(body,iterations=3)
    for x in range(body.shape[0]): body[x]=ndi.binary_fill_holes(body[x])
    for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
    u=np.where(body,u,0)
    q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)        # 64 grey levels: about a third smaller to download
    s_=b64(q); fn=f'cmri2_{src.replace("_","")}_part00.txt'; open(OUT+fn,'w').write(s_); files.append(fn); tot+=len(s_)
    nib.save(nib.Nifti1Image(q,np.diag([*pix,1.0])),C+f'out_{src}.nii.gz')
    print(name,fn,'%.1f MB'%(len(s_)/1e6),q.shape,'median',np.median(q[q>0]))
print('total %.1f MB'%(tot/1e6))
sg=np.asarray(nib.load(C+'labels.nii.gz').dataobj).astype(np.uint8); open(OUT+'cmri2_seg.b64.txt','w').write(b64(sg))
kid=json.load(open(C+'kid.json')); old={l['key']:l for l in json.load(open(SITE+'cmri2_labels.json'))}
L=[]
for k,i in sorted(kid.items(),key=lambda t:t[1]):
    if k in old: d=dict(old[k])
    else:
        a,b=k.split('_')[1:]; d=dict(old['disc_C7_T1']); d['key']=k; d['name']=f'{a}/{b} disc'
    d['id']=i; pts=np.array(np.where(sg==i)).T; cen=pts.mean(0); pt=pts[np.argmin(((pts-cen)**2*np.array(pix)**2).sum(1))]
    d['f']=[round((pt[j]+0.5)/sg.shape[j],4) for j in range(3)]; L.append(d)
json.dump(L,open(OUT+'cmri2_labels.json','w'))
case={"ct":[files[0]],"seg":["cmri2_seg.b64.txt"],"phases":[{"ct":[f],"seg":["cmri2_seg.b64.txt"]} for f in files],"labels":"cmri2_labels.json","dims":list(map(int,sg.shape)),"fig":[12,36],"mr":True}
json.dump(case,open(OUT+'cmri2_case.json','w')); print(case['dims'],[ (l['key'],l['name'],l['f']) for l in L][:3])
