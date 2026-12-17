"""Write the site files for lspine from the working grid (work.nii.gz + a7_labels.nii.gz)."""
import json, gzip, base64, re, numpy as np, nibabel as nib
from scipy import ndimage as ndi
W='/home/claude/work'; SITE='/home/claude/rtanatomy/site'; OUT=W+'/out'
im=nib.load(f'{W}/nii/work.nii.gz'); pix=tuple(round(abs(float(v)),4) for v in im.header.get_zooms()[:3])
CX0,CX1,CY0=10,354,46   # final trim on the working grid: lateral soft tissue and the front of the abdomen, to keep the download near 30 MB
ct=np.asarray(im.dataobj)[CX0:CX1,CY0:][::-1,::-1]; sg=np.asarray(nib.load(f'{W}/seg/a7_labels.nii.gz').dataobj)[CX0:CX1,CY0:][::-1,::-1]   # viewer order: x = patient right +, y = anterior +, z = superior +
# blank the couch and anything outside the body
body=ct>-350; body=ndi.binary_opening(body,np.ones((3,3,1),bool)); lab,k=ndi.label(body); sizes=ndi.sum(body,lab,range(1,k+1)); body=lab==(int(np.argmax(sizes))+1)
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
body=ndi.binary_dilation(body,iterations=2)
w=np.where(body.any((0,2)))[0]; y0,y1=max(0,w.min()-2),min(body.shape[1],w.max()+3)
ct=np.where(body,ct,-1024)[:,y0:y1]; sg=np.where(body,sg,0).astype(np.uint8)[:,y0:y1]
old=json.load(open(f'{SITE}/lspine_case.json')); lut=np.array(old['lut'])
edges=(lut[1:]+lut[:-1])/2; idx=np.searchsorted(edges,ct.ravel()).reshape(ct.shape).astype(np.uint8)
def nii_b64(a):
    n=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*pix,1.0])); n.header.set_data_dtype(np.uint8); n.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(n.to_bytes(),9)).decode()
c=nii_b64(idx); s=nii_b64(sg); print('ct b64 MB',len(c)/1e6,'seg',len(s)/1e6,idx.shape,pix)
P=14500000; names=[]
for i in range(0,len(c),P):
    n=f'lspine_ct_part{i//P:02d}.txt'; open(f'{OUT}/{n}','w').write(c[i:i+P]); names.append(n)
open(f'{OUT}/lspine_seg.b64.txt','w').write(s)
k2id=json.load(open(f'{W}/seg/k2id.json')); oldL=json.load(open(f'{SITE}/lspine_labels.json')); byk={l['key']:l for l in oldL}
cnt=np.bincount(sg.ravel(),minlength=256)
def meta(k):
    if k in byk: return dict(byk[k])
    if k=='disc_L5_S1': d=dict(byk['disc_L4_L5']); d['key']=k; d['name']='L5/S1 disc'; return d
    m=re.match(r'(facet|foramen)_L5_S1_(left|right)$',k); d=dict(byk[f'{m.group(1)}_L4_L5_{m.group(2)}']); d['key']=k
    d['name']=f"{m.group(2).capitalize()} L5/S1 "+('facet joint' if m.group(1)=='facet' else 'neural foramen'); return d
L=[]
for k,i in sorted(k2id.items(),key=lambda t:t[1]):
    if cnt[i]==0: print('EMPTY, dropped:',k); continue
    d=meta(k); d['id']=i
    pts=np.array(np.where(sg==i)).T; cen=pts.mean(0); p=pts[np.argmin((((pts-cen)*np.array(pix))**2).sum(1))]
    d['f']=[round((p[j]+0.5)/sg.shape[j],4) for j in range(3)]; L.append(d)
json.dump(L,open(f'{OUT}/lspine_labels.json','w'))
case=dict(old); case['ct']=names; case['dims']=list(map(int,idx.shape)); case['fig']=[57,93]; case.pop('mm',None)
json.dump(case,open(f'{OUT}/lspine_case.json','w'))
print(len(L),'labels',names,case['dims'])
