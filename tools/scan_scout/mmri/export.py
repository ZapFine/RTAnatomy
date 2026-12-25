import sys; sys.path.insert(0,'/home/claude/rt-prostate/tools/test_builder')
import vol,json,gzip,base64,struct,numpy as np,nibabel as nib,os
from scipy import ndimage as ndi
SITE='/home/claude/rt-prostate/site/'
def addseg(cid):
    S=np.load(f'g/{cid}_seg.npy'); fn=SITE+f'{cid}_seg.b64.txt'; raw=bytearray(gzip.decompress(base64.b64decode(open(fn).read())))
    off=int(round(struct.unpack_from('<f',raw,108)[0])); old=np.frombuffer(bytes(raw[off:off+S.size]),np.uint8); new=S.transpose(2,1,0).ravel().astype(np.uint8)
    ids={i for i,*_ in json.load(open(f'g/{cid}_new.json'))}; o=np.where(np.isin(old,list(ids)),0,old); assert (new[o>0]==o[o>0]).all()
    raw[off:off+S.size]=new.tobytes(); open(fn,'w').write(base64.b64encode(gzip.compress(bytes(raw),9,mtime=0)).decode())
    L=[l for l in json.load(open(SITE+f'{cid}_labels.json')) if l['id'] not in ids]
    for i,k,n,c,t in json.load(open(f'g/{cid}_new.json')): L.append(lab(S,i,k,n,c,t))
    json.dump(L,open(SITE+f'{cid}_labels.json','w'),indent=0 if cid=='mpelvis' else None); print(cid,len(L))
def lab(S,i,k,n,c,t):
    p=np.argwhere(S==i); cen=p.mean(0); q=p[np.argmin(((p-cen)**2).sum(1))]
    return dict(id=i,key=k,name=n,cat=c,f=[round((q[j]+.5)/S.shape[j],4) for j in range(3)],tier=t)
SP=.7
def b64(a):
    im=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([SP]*3+[1.])); im.header.set_data_dtype(np.uint8); im.header.set_zooms((SP,)*3); return base64.b64encode(gzip.compress(im.to_bytes(),9,mtime=0)).decode()
def mmri():
    S=np.asarray(nib.load('g/seg.nii.gz').dataobj); L=json.load(open('g/labels.json')); files=[]; tot=0
    for k in('ax','sag','cor'):
        a=nib.load(f'g/{k}.nii.gz').get_fdata().astype('f4'); u=np.clip(a/np.percentile(a[a>0],99.4),0,1)**.8*255; q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype('u1')
        f=f'mmri_{k}_part00.txt'; s=b64(q); open(SITE+f,'w').write(s); files.append(f); tot+=len(s)
    s=b64(S.astype('u1')); open(SITE+'mmri_seg.b64.txt','w').write(s); print('MB',tot/1e6)
    json.dump([lab(S,i+1,*l) for i,l in enumerate(L)],open(SITE+'mmri_labels.json','w'))
    json.dump({"ct":[files[0]],"seg":["mmri_seg.b64.txt"],"phases":[{"ct":[f],"seg":["mmri_seg.b64.txt"]} for f in files],"labels":"mmri_labels.json","dims":list(map(int,S.shape)),"mm":SP,"fig":[2,30],"mr":True},open(SITE+'mmri_case.json','w'))
addseg('pmri'); addseg('mpelvis'); mmri()
