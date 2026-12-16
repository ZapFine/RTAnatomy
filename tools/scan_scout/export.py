import json, gzip, base64, io, numpy as np, nibabel as nib
W='/home/claude/work'; SITE='/home/claude/rtanatomy/site'; OUT=W+'/out'
ct=np.asarray(nib.load(f'{W}/nii/m7_crop.nii.gz').dataobj); sg=np.asarray(nib.load(f'{W}/seg/m7_labels.nii.gz').dataobj)
X0,X1,Y0,Y1,Z0,Z1=58,344,60,346,84,420
ct=ct[X0:X1,Y0:Y1,Z0:Z1][::-1,::-1]; sg=sg[X0:X1,Y0:Y1,Z0:Z1][::-1,::-1]
# blank the couch / anything outside the body
from scipy import ndimage as ndi
body=ct>-350; body=ndi.binary_opening(body,np.ones((3,3,1),bool)); lab,k=ndi.label(body); sizes=ndi.sum(body,lab,range(1,k+1)); body=lab==(int(np.argmax(sizes))+1)
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
body=ndi.binary_dilation(body,iterations=2)
ct=np.where(body,ct,-1024)[30:256,44:286]; sg=np.where(body,sg,0).astype(np.uint8)[30:256,44:286]
old=json.load(open(f'{SITE}/cspine_case.json')); lut=np.array(old['lut'])
edges=(lut[1:]+lut[:-1])/2; idx=np.searchsorted(edges,ct.ravel()).reshape(ct.shape).astype(np.uint8)
pix=(0.9238,0.9238,0.6006)
def nii_bytes(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([pix[0],pix[1],pix[2],1.0])); im.header.set_data_dtype(np.uint8); im.header.set_zooms(pix)
    bio=io.BytesIO(); 
    raw=im.to_bytes()
    return base64.b64encode(gzip.compress(raw,9)).decode()
c=nii_bytes(idx); s=nii_bytes(sg); print('ct b64 MB',len(c)/1e6,'seg',len(s)/1e6, idx.shape)
P=14500000; parts=[c[i:i+P] for i in range(0,len(c),P)]
names=[]
for i,p in enumerate(parts):
    n=f'cspine_ct_part{i:02d}.txt'; open(f'{OUT}/{n}','w').write(p); names.append(n)
open(f'{OUT}/cspine_seg.b64.txt','w').write(s)
# labels
k2id=json.load(open(f'{W}/seg/k2id.json')); oldL=json.load(open(f'{SITE}/cspine_labels.json')); byk={l['key']:l for l in oldL}
cnt=np.bincount(sg.ravel(),minlength=256)
def meta(k):
    if k in byk: return dict(byk[k])
    import re
    m=re.match(r'(tforamen|facet)_(.*)_(left|right)$',k); side=m.group(3).capitalize(); lv=m.group(2).replace('_','/')
    twin=byk.get(k.replace('left','X').replace('right','left').replace('X','right')) or next(l for l in oldL if l['key'].startswith(m.group(1)))
    d=dict(twin); d['key']=k; d['name']=f"{side} {lv} "+('transverse foramen' if m.group(1)=='tforamen' else 'facet joint'); return d
L=[]
for k,i in sorted(k2id.items(), key=lambda t:t[1]):
    if cnt[i]==0: print('EMPTY',k); continue
    d=meta(k); d['id']=i
    pts=np.array(np.where(sg==i)).T; cen=pts.mean(0); p=pts[np.argmin(((pts-cen)**2*np.array(pix)**2).sum(1))]
    d['f']=[round((p[j]+0.5)/sg.shape[j],4) for j in range(3)]
    L.append(d)
json.dump(L,open(f'{OUT}/cspine_labels.json','w'))
case=dict(old); case['ct']=names; case['dims']=list(map(int,idx.shape)); case.pop('mm',None)
json.dump(case,open(f'{OUT}/cspine_case.json','w'))
print(len(L),'labels', names, case['dims'])
nib.save(nib.Nifti1Image(sg,np.diag([*pix,1])),f'{W}/out_seg.nii.gz'); nib.save(nib.Nifti1Image(lut[idx].astype(np.int16),np.diag([*pix,1])),f'{W}/out_ct.nii.gz')
