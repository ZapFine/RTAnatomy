import sys,numpy as np,nibabel as nib,colorsys
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
# ov.py seg out view cols size s1,s2,... [ids]
sf,o,view,cols,S,ss=sys.argv[1:7]; cols=int(cols);S=int(S); ct=np.asarray(nib.load('nii/hn68.nii.gz').dataobj); sg=np.asarray(nib.load(sf).dataobj)
only=set(map(int,sys.argv[7].split(','))) if len(sys.argv)>7 else None
def cut(a,s): return {'ax':lambda:a[:,:,s].T,'cor':lambda:a[:,s,::-1].T,'sag':lambda:a[s,:,::-1].T}[view]()
T=[]
for s in map(int,ss.split(',')):
    g=np.clip((cut(ct,s)+160)/400*255,0,255).astype(np.uint8); l=cut(sg,s); h=int(S*g.shape[0]/g.shape[1]); im=np.array(Image.fromarray(g).resize((S,h),Image.BICUBIC).convert('RGB')); L=np.array(Image.fromarray(l.astype(np.uint8)).resize((S,h),Image.NEAREST))
    for i in np.unique(L):
        if i==0 or (only and i not in only): continue
        m=L==i; e=m&~ndi.binary_erosion(m); im[e]=[int(255*c) for c in colorsys.hsv_to_rgb((i*0.381966)%1,.9,1)]
    im=Image.fromarray(im); ImageDraw.Draw(im).text((4,4),f'{view} {s}',fill=(255,255,0)); T.append(im)
H=T[0].height; O=Image.new('RGB',(cols*S,-(-len(T)//cols)*H))
for k,i in enumerate(T): O.paste(i,((k%cols)*S,(k//cols)*H))
O.save(o,quality=90); print(O.size)
