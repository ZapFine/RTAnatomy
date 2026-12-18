import sys, nibabel as nib, numpy as np
from PIL import Image
def tri(f, out, scale=1.5, pos=(0.5,0.5,0.5)):
    im=nib.as_closest_canonical(nib.load(f)); a=np.asarray(im.dataobj).astype(np.float32); z=im.header.get_zooms()[:3]
    hi=np.percentile(a,99.7); a=np.clip(a/hi*255,0,255).astype(np.uint8)
    i,j,k=[int(s*p) for s,p in zip(a.shape,pos)]
    sl=[(a[i,:,:].T[::-1,::-1],z[1],z[2]),(a[:,:,k].T[::-1,::-1],z[0],z[1]),(a[:,j,:].T[::-1,::-1],z[0],z[2])]
    ims=[Image.fromarray(s).resize((max(1,int(s.shape[1]*sx*scale)),max(1,int(s.shape[0]*sy*scale))),Image.LANCZOS) for s,sx,sy in sl]
    W=sum(i.width for i in ims); H=max(i.height for i in ims); o=Image.new('L',(W,H)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(out); print(out,o.size)
if __name__=='__main__':
    pos=tuple(float(x) for x in sys.argv[4].split(',')) if len(sys.argv)>4 else (0.5,0.5,0.5)
    tri(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1.5,pos)
