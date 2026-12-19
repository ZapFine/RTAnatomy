import numpy as np, nibabel as nib, colorsys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
def win(a,c,w): return (np.clip((a-(c-w/2))/w,0,1)*255).astype(np.uint8)
def colour(i):
    r,g,b=colorsys.hsv_to_rgb((i*0.61803)%1,0.85,1.0); return np.array([r,g,b])*255
def panel(ct2,sg2,c=40,w=400,scale=2,fill=0.35,names=None):
    g=win(ct2,c,w).astype(np.float32); rgb=np.stack([g,g,g],-1)
    for i in np.unique(sg2):
        if i==0: continue
        m=sg2==i; col=colour(int(i)); edge=m&~ndi.binary_erosion(m)
        rgb[m]=rgb[m]*(1-fill)+col*fill; rgb[edge]=col
    im=Image.fromarray(rgb.astype(np.uint8)).resize((ct2.shape[1]*scale,ct2.shape[0]*scale),Image.NEAREST)
    if names:
        d=ImageDraw.Draw(im)
        for i in np.unique(sg2):
            if i==0 or int(i) not in names: continue
            ys,xs=np.where(sg2==i); d.text((xs.mean()*scale-10,ys.mean()*scale-4),names[int(i)][:14],fill=(255,255,255))
    return im
def ax(ct,sg,z,**k): return panel(ct[:,:,z].T,sg[:,:,z].T,**k)
def cor(ct,sg,y,**k): return panel(ct[:,y,::-1].T,sg[:,y,::-1].T,**k)
def sag(ct,sg,x,**k): return panel(ct[x,:,::-1].T,sg[x,:,::-1].T,**k)
def grid(tiles,ncol,out):
    w=max(t.width for t in tiles); h=max(t.height for t in tiles); n=len(tiles)
    M=Image.new('RGB',(w*ncol,h*((n+ncol-1)//ncol)))
    for i,t in enumerate(tiles): M.paste(t,((i%ncol)*w,(i//ncol)*h))
    M.save(out); print(out,M.size)
