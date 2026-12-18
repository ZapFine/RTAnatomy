import sys, numpy as np, nibabel as nib
from PIL import Image
def win(a,c,w): return (np.clip((a-(c-w/2))/w,0,1)*255).astype(np.uint8)
path,out=sys.argv[1:3]; im=nib.load(path); a=np.asarray(im.dataobj); sz=im.header.get_zooms()[2]
nz=a.shape[2]
# lung extent
from scipy import ndimage as ndi
frac=[]
for z in range(nz):
    sl=a[::4,::4,z]; body=ndi.binary_fill_holes(ndi.binary_opening(sl>-300,iterations=2)); frac.append(((sl<-700)&ndi.binary_erosion(body,iterations=3)).sum())
frac=np.array(frac)
zs=np.where(frac>frac.max()*0.08)[0]; top=zs[-1]; bot=zs[0]; print('lung z',bot,top,'len mm',(top-bot)*sz,'above apex mm',(nz-1-top)*sz)
mm=[ -1, 20, 0, -30, -60, -85, -110, -150]  # relative to apex (mm); -1 = top slice
tiles=[]
for d in mm:
    z=nz-1 if d==-1 else int(np.clip(top+d/sz,0,nz-1))
    tiles.append(Image.fromarray(win(a[:,:,z].T,40,400)).resize((384,384)))
for d in (-40,-85,-150):
    z=int(top+d/sz); tiles.append(Image.fromarray(win(a[:,:,z].T,-600,1500)).resize((384,384)))
M=Image.new('L',(384*4,384*3))
for i,t in enumerate(tiles): M.paste(t,((i%4)*384,(i//4)*384))
M.save(out)
