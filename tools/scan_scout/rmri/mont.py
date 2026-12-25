import nibabel as nib,numpy as np,sys
from PIL import Image,ImageDraw
f,plane,step,cols,w,out=sys.argv[1:7]; step,cols,w=int(step),int(cols),int(w)
i=nib.as_closest_canonical(nib.load(f)); d=np.asarray(i.dataobj).astype(float); z=i.header.get_zooms(); print(d.shape,z[:3],np.round(i.affine,2).tolist())
d=np.clip(d/np.percentile(d[d>0],99),0,1); ax={'sag':0,'cor':1,'ax':2}[plane]; t=[]
a0=int(sys.argv[7]) if len(sys.argv)>7 else 0; a1=int(sys.argv[8]) if len(sys.argv)>8 else d.shape[ax]
for s in range(a0,a1,step):
    a=np.take(d,s,axis=ax).T[::-1,::-1]; o=[k for k in range(3) if k!=ax]; h=int(w*a.shape[0]*z[o[1]]/(a.shape[1]*z[o[0]]))
    im=Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC); ImageDraw.Draw(im).text((4,4),str(s),fill=255); t.append(np.array(im))
while len(t)%cols:t.append(t[0]*0)
Image.fromarray(np.vstack([np.hstack(t[k:k+cols]) for k in range(0,len(t),cols)])).save(out,quality=85)
