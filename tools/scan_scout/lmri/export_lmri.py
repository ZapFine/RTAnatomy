"""Write the site files for the new lmri (CMB-LCA MSB-05756). The grid is already in the viewer's order (x to patient right, y to the front, z up)."""
import json, gzip, base64, numpy as np, nibabel as nib, sys, os
from scipy import ndimage as ndi
C='/root/w/lm/'; SITE='/home/claude/rtanatomy/site/'; OUT=sys.argv[1] if len(sys.argv)>1 else '/root/w/out/'
os.makedirs(OUT,exist_ok=True)
pix=(0.75,0.55,0.6)
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*pix,1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
# name, source, percentile mapped to white, gamma
PH=[('Sag T2','t2',99.6,0.8),('Sag T1','t1',99.8,1.0),('Sag T2 fat-sat','t2fs',99.7,0.75),('Axial T2','axt2',99.6,0.8),('Axial T1','axt1',99.8,1.0),('Coronal T2','cort2',99.6,0.8)]
PH=[p for p in PH if p[1] in (sys.argv[2].split(',') if len(sys.argv)>2 else [q[1] for q in PH])]
files=[]; tot=0
for name,src,p,g in PH:
    a=np.asarray(nib.load(C+src+'.nii.gz').dataobj).astype(np.float32)
    hi=np.percentile(a[a>0],p); u=np.clip(a/hi,0,1)**g*255
    q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)        # 64 grey levels: about a third smaller to download
    s_=b64(q); fn=f'lmri_{src}_part00.txt'; open(OUT+fn,'w').write(s_); files.append(fn); tot+=len(s_)
    nib.save(nib.Nifti1Image(q,np.diag([*pix,1.0])),C+f'out_{src}.nii.gz')
    print(name,fn,'%.1f MB'%(len(s_)/1e6),q.shape,'median',np.median(q[q>0]))
print('total %.1f MB'%(tot/1e6))
sg=np.asarray(nib.load(C+'labels.nii.gz').dataobj).astype(np.uint8); open(OUT+'lmri_seg.b64.txt','w').write(b64(sg))
kid=json.load(open(C+'kid.json')); old={l['key']:l for l in json.load(open(SITE+'lmri2_labels.json'))}
new={'kidney_right':dict(name='Right kidney',cat='Organs',tier='sup'),'kidney_left':dict(name='Left kidney',cat='Organs',tier='sup')}
L=[]
for k,i in sorted(kid.items(),key=lambda t:t[1]):
    if not (sg==i).any(): print('not outlined:',k); continue
    d=dict(old[k]) if k in old else dict(key=k,**new[k])
    if k=='spinal_cord': d['name']='Spinal cord (lowest part)'
    if k=='vertebrae_T11': d['name']='T11 vertebra (lower edge only)'
    d['id']=i; pts=np.array(np.where(sg==i)).T; cen=pts.mean(0); pt=pts[np.argmin(((pts-cen)**2*np.array(pix)**2).sum(1))]
    d['f']=[round((pt[j]+0.5)/sg.shape[j],4) for j in range(3)]; L.append(d)
json.dump(L,open(OUT+'lmri_labels.json','w'))
case={"ct":[files[0]],"seg":["lmri_seg.b64.txt"],"phases":[{"ct":[f],"seg":["lmri_seg.b64.txt"]} for f in files],"labels":"lmri_labels.json","dims":list(map(int,sg.shape)),"fig":[52,88],"mr":True}
json.dump(case,open(OUT+'lmri_case.json','w')); print(case['dims'],json.dumps(L)[:300])
