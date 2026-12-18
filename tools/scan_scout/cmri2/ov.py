import sys, nibabel as nib, numpy as np
from PIL import Image
img,lab,out=sys.argv[1],sys.argv[2],sys.argv[3]; sc=float(sys.argv[4]) if len(sys.argv)>4 else 2.5
a=np.asarray(nib.load('/root/w/cm/'+img).dataobj); z=nib.load('/root/w/cm/'+img).header.get_zooms(); l=np.asarray(nib.load('/root/w/cm/'+lab).dataobj).astype(int)
a=np.clip((a/np.percentile(a[a>0],99.5))**0.7*255,0,255).astype(np.uint8)
rng=np.random.RandomState(3); pal=rng.randint(60,255,(256,3)); pal[1]=(255,220,0); pal[2]=(0,170,255)
def one(s,ls,sx,sy):
    rgb=np.stack([s]*3,-1).astype(np.float32); m=ls>0; e=m&~( (ls==np.roll(ls,1,0))&(ls==np.roll(ls,-1,0))&(ls==np.roll(ls,1,1))&(ls==np.roll(ls,-1,1)) )
    rgb[m]=rgb[m]*0.7+pal[ls[m]]*0.3; rgb[e]=pal[ls[e]]
    return Image.fromarray(rgb.astype(np.uint8)).resize((int(s.shape[1]*sx*sc),int(s.shape[0]*sy*sc)),Image.NEAREST)
spec=sys.argv[5:] or ['sag:68','sag:60','cor:105','ax:340','ax:300','ax:228','ax:175','ax:120','ax:60']
ims=[]
for sp in spec:
    p,i=sp.split(':'); i=int(i)
    if p=='sag': ims.append(one(a[i].T[::-1,::-1],l[i].T[::-1,::-1],z[1],z[2]))
    if p=='cor': ims.append(one(a[:,i].T[::-1,::-1],l[:,i].T[::-1,::-1],z[0],z[2]))
    if p=='ax': ims.append(one(a[:,:,i].T[::-1,::-1],l[:,:,i].T[::-1,::-1],z[0],z[1]))
W=sum(i.width for i in ims); H=max(i.height for i in ims)
if W>2000:
    # wrap
    rows=[[]];w=0
    for i in ims:
        if w+i.width>1900: rows.append([]); w=0
        rows[-1].append(i); w+=i.width
    H=sum(max(i.height for i in r) for r in rows); W=max(sum(i.width for i in r) for r in rows); o=Image.new('RGB',(W,H)); y=0
    for r in rows:
        x=0
        for i in r: o.paste(i,(x,y)); x+=i.width
        y+=max(i.height for i in r)
else:
    o=Image.new('RGB',(W,H)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(out); print(out,o.size)
