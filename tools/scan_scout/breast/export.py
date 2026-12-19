"""Write the site files for `breast` from the working grid: trim the bottom, blank outside the body, viewer order, 8-bit lut indexes, base64 gzip NIfTI parts, labels, case json."""
import numpy as np, nibabel as nib, json, gzip, base64, sys
from scipy import ndimage as ndi
W='/root/w'; SITE='/home/claude/rtanatomy/site'; OUT=W+'/out'; ID='breast'; MM=1.0; ZCUT=46
DROP={'rib_right_11','rib_left_11','rib_right_12','rib_left_12','thvertebra_T11','thvertebra_T12','cvertebra_C5'}   # only a sliver is in the scan
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj)[:,:,ZCUT:]; s=np.asarray(nib.load(f'{W}/seg/w_final.nii.gz').dataobj)[:,:,ZCUT:].copy()
D=json.load(open(f'{W}/seg/D.json'))
body=np.unpackbits(np.load(f'{W}/seg/body.npy'))[:im.shape[0]*im.shape[1]*im.shape[2]].reshape(im.shape).astype(bool)[:,:,ZCUT:]
body=ndi.binary_dilation(body,iterations=2)
ct=np.where(body,ct,-1024)
xs=np.where(body.any((1,2)))[0]; ys=np.where(body.any((0,2)))[0]; print('body x',xs[0],xs[-1],'y',ys[0],ys[-1],ct.shape)
X0,X1=max(0,xs[0]-2),min(ct.shape[0],xs[-1]+3); Y0,Y1=max(0,ys[0]-2),min(ct.shape[1],ys[-1]+3); ct=ct[X0:X1,Y0:Y1]; s=s[X0:X1,Y0:Y1]
for i,(k,*_) in enumerate(D,1):
    if k in DROP: s[s==i]=0
ctv=ct[::-1,::-1]; sgv=s[::-1,::-1]      # viewer order: x to patient right, y to anterior, z up
lut=np.array(json.load(open(f'{SITE}/gyn_case.json'))['lut']); edges=(lut[1:]+lut[:-1])/2
idx=np.searchsorted(edges,ctv.ravel()).reshape(ctv.shape).astype(np.uint8)
pix=(MM,MM,MM)
def b64(a):
    n=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*pix,1.0])); n.header.set_data_dtype(np.uint8); n.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(n.to_bytes(),9)).decode()
c=b64(idx); g=b64(sgv); print('ct b64 MB',len(c)/1e6,'seg MB',len(g)/1e6,idx.shape)
P=14500000; names=[]
for i in range(0,len(c),P):
    n=f'{ID}_ct_part{i//P:02d}.txt'; open(f'{OUT}/{n}','w').write(c[i:i+P]); names.append(n)
open(f'{OUT}/{ID}_seg.b64.txt','w').write(g)
L=[]; cnt=np.bincount(sgv.ravel(),minlength=len(D)+1)
for i,(k,name,cat,tier) in enumerate(D,1):
    if cnt[i]==0: print('EMPTY',k); continue
    pts=np.array(np.where(sgv==i)).T; cen=pts.mean(0); p=pts[np.argmin(((pts-cen)**2).sum(1))]
    L.append(dict(id=i,key=k,name=name,cat=cat,f=[round((p[j]+0.5)/sgv.shape[j],4) for j in range(3)],tier=tier))
json.dump(L,open(f'{OUT}/{ID}_labels.json','w'))
fig=[26,54]
json.dump(dict(ct=names,seg=[f'{ID}_seg.b64.txt'],phases=None,labels=f'{ID}_labels.json',lut=lut.tolist(),dims=list(map(int,idx.shape)),mm=MM,fig=fig),open(f'{OUT}/{ID}_case.json','w'))
np.save(f'{OUT}/chk_ct.npy',ctv); np.save(f'{OUT}/chk_seg.npy',sgv)
print(len(L),'labels',names)
