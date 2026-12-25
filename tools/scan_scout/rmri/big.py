import nibabel as nib,numpy as np,sys
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
# big.py vol seg|- out scale x0 x1 y0 y1 zlist cols [plane]
vol,seg,out,sc,x0,x1,y0,y1,zs,cols=sys.argv[1:11]; pl=sys.argv[11] if len(sys.argv)>11 else 'ax'
sc,x0,x1,y0,y1,cols=[int(v) for v in (sc,x0,x1,y0,y1,cols)]
d=np.asarray(nib.load(vol).dataobj).astype(np.float32); d=np.clip(d/np.percentile(d[d>0],99),0,1)**.9
s=np.asarray(nib.load(seg).dataobj) if seg!='-' else None
import colorsys
col=lambda i:tuple(int(255*c) for c in colorsys.hsv_to_rgb((i*0.381)%1,0.85,1))
T=[]
ax={'sag':0,'cor':1,'ax':2}[pl]
for z in [int(v) for v in zs.split(',')]:
    a=np.take(d,z,axis=ax)[x0:x1,y0:y1]; W,H=(x1-x0)*sc,(y1-y0)*sc
    im=Image.fromarray((a.T[::-1,::-1]*255).astype('uint8')).resize((W,H),Image.BICUBIC).convert('RGB')
    if s is not None:
        q=np.take(s,z,axis=ax)[x0:x1,y0:y1].T[::-1,::-1]; q=np.kron(q,np.ones((sc,sc),int)); arr=np.array(im)
        e=(q!=np.roll(q,1,0))|(q!=np.roll(q,1,1))|(q!=np.roll(q,-1,0))|(q!=np.roll(q,-1,1))
        for i in np.unique(q):
            if i: arr[e&(q==i)]=col(int(i))
        im=Image.fromarray(arr)
    g=ImageDraw.Draw(im)
    for x in range((x0+9)//10*10,x1,10):
        X=(x1-x-.5)*sc; g.line([X,0,X,H],fill=(255,255,0) if x%50==0 else (90,90,60)) if x%20==0 else None
        if x%20==0:g.text((X+2,2),str(x),fill=(255,255,0))
    for y in range((y0+9)//10*10,y1,10):
        Y=(y1-y-.5)*sc; g.line([0,Y,W,Y],fill=(0,255,255) if y%50==0 else (50,90,90)) if y%20==0 else None
        if y%20==0:g.text((2,Y+1),str(y),fill=(0,255,255))
    g.text((W-60,H-14),'%s %d'%(pl,z),fill=(255,120,120)); T.append(np.array(im))
while len(T)%cols:T.append(T[0]*0)
Image.fromarray(np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)])).save(out,quality=88)
