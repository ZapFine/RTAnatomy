import numpy as np,nibabel as nib
from scipy import ndimage as ndi
im=nib.load('nii/hn68.nii.gz'); c=np.asarray(im.dataobj); b=np.asarray(nib.load('seg/headneck_bones_vessels.nii.gz').dataobj)
def run(p,z0,z1,step,thr=275,maxa=140,verb=True):
    prev=None; res={}
    for z in range(z0,z1,step):
        s=ndi.gaussian_filter(c[:,:,z].astype(np.float32),.5); 
        for t in (thr,thr+50,thr+110):
            lab,k=ndi.label(s>t)
            if prev is None: D=ndi.distance_transform_edt(~(lab>0),return_indices=True); i=lab[tuple(D[1][:,int(p[0]),int(p[1])])]
            else:
                ov=np.bincount(lab[prev],minlength=k+1); ov[0]=0; i=ov.argmax() if ov.max()>0 else 0
            if not i: break
            m=lab==i
            if m.sum()<=maxa: break
        if not i or m.sum()>maxa*1.5:
            if verb: print('stop',z,int(m.sum()) if i else 0); 
            break
        q=np.argwhere(m).mean(0); res[z]=(m,q); prev=m if m.sum()>3 else prev
    return res
if __name__=='__main__':
    for s,p in (('right',(146,181)),('left',(218,183))):
        r=run(p,240,60,-1)
        print(s,[(z,int(m.sum()),*q.round().astype(int)) for z,(m,q) in list(r.items())[::6]])
        r=run(p,240,300,1); print(s,'up',[(z,int(m.sum()),*q.round().astype(int)) for z,(m,q) in list(r.items())[::6]])
