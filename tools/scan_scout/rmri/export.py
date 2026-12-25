"""Site files for rmri: three T2 stacks on one 0.75 mm RAS grid, 64 grey levels."""
import json,gzip,base64,numpy as np,nibabel as nib
OUT='out/';ID='rmri';SP=.75
def b64(a):
    im=nib.Nifti1Image(np.asfortranarray(a),np.diag([SP,SP,SP,1.])); im.header.set_data_dtype(np.uint8); im.header.set_zooms((SP,)*3); return base64.b64encode(gzip.compress(im.to_bytes(),9)).decode()
fs=[]
for k in('ax','sag','cor'):
    a=np.asarray(nib.load(f'g_{k}.nii.gz').dataobj).astype(np.float32); u=np.clip(a/np.percentile(a[a>0],99.5),0,1)**.85*255; q=np.where(u>=2,np.clip(np.floor(u/4)*4+2,0,255),0).astype(np.uint8)
    s=b64(q); f=f'{ID}_t2{k}_part00.txt'; open(OUT+f,'w').write(s); fs.append(f); print(f,len(s)/1e6)
S=np.asarray(nib.load('seg.nii.gz').dataobj).astype(np.uint8); s=b64(S); open(OUT+f'{ID}_seg.b64.txt','w').write(s); print(len(s)/1e6)
out=[]
for i,(key,name,cat,tier,c) in enumerate(json.load(open('labels.json')),1):
    p=np.argwhere(S==i); n=np.bincount(p[:,2]); cen=p.mean(0); pt=p[np.argmin(((p-cen)**2).sum(1))]
    d=dict(id=i,key=key,name=name,cat=cat,f=[round((pt[j]+.5)/S.shape[j],4) for j in range(3)],tier=tier)
    if c:d['c']=c
    out.append(d)
json.dump(out,open(OUT+f'{ID}_labels.json','w'))
json.dump({"ct":[fs[0]],"seg":[f"{ID}_seg.b64.txt"],"phases":[{"ct":[f],"seg":[f"{ID}_seg.b64.txt"]} for f in fs],"labels":f"{ID}_labels.json","dims":list(map(int,S.shape)),"mm":SP,"fig":[2,22],"mr":True},open(OUT+f'{ID}_case.json','w'))
print([(d['key'],[round(d['f'][j]*S.shape[j]) for j in range(3)]) for d in out])
