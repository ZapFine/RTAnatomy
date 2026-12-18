import sys, nibabel as nib, numpy as np
from PIL import Image
f,out,plane,n,scale=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5])
lo,hi=(float(x) for x in sys.argv[6].split(',')) if len(sys.argv)>6 else (0.1,0.9)
im=nib.as_closest_canonical(nib.load(f)); a=np.asarray(im.dataobj).astype(np.float32); z=im.header.get_zooms()[:3]
a=np.clip(a/np.percentile(a,99.7)*255,0,255).astype(np.uint8)
ax={'sag':0,'cor':1,'ax':2}[plane]; ims=[]
for p in np.linspace(lo,hi,n):
    i=int(a.shape[ax]*p)
    s,sx,sy={'sag':(a[i].T[::-1,::-1],z[1],z[2]),'cor':(a[:,i].T[::-1,::-1],z[0],z[2]),'ax':(a[:,:,i].T[::-1,::-1],z[0],z[1])}[plane]
    ims.append(Image.fromarray(s).resize((int(s.shape[1]*sx*scale),int(s.shape[0]*sy*scale)),Image.LANCZOS))
cols=min(n,int(sys.argv[7]) if len(sys.argv)>7 else 4); rows=-(-n//cols); w,h=ims[0].size
o=Image.new('L',(w*cols,h*rows))
for k,i in enumerate(ims): o.paste(i,((k%cols)*w,(k//cols)*h))
o.save(out); print(out,o.size)
