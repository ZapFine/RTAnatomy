import nibabel as nib,numpy as np,sys
from PIL import Image
from scipy import ndimage as ndi
def img(f,plane,sl,w=430):
    i=nib.as_closest_canonical(nib.load(f)); d=np.asarray(i.dataobj).astype(float); z=i.header.get_zooms()
    if d.ndim>3:d=d[...,0]
    hi=np.percentile(d[d>0],99.3); d=np.clip(d/hi,0,1)
    ax={'sag':0,'cor':1,'ax':2}[plane]; n=d.shape[ax]
    out=[]
    for s in sl:
        a=np.take(d,int(s*n),axis=ax); o=[k for k in range(3) if k!=ax]; a=a.T[::-1]
        a=a[:,::-1] # patient right on left; sag anterior left
        h=int(w*a.shape[0]*z[o[1]]/(a.shape[1]*z[o[0]])); out.append(np.array(Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC)))
    return np.hstack(out)
if __name__=='__main__':
    out=sys.argv[1]; rows=[]
    for a in sys.argv[2:]:
        f,p,s=a.split(':'); rows.append(img(f,p,[float(x) for x in s.split(',')]))
    W=max(r.shape[1] for r in rows); rows=[np.pad(r,((0,4),(0,W-r.shape[1]))) for r in rows]
    Image.fromarray(np.vstack(rows)).save(out,quality=88)
