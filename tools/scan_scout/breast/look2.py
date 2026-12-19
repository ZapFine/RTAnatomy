import sys, numpy as np, nibabel as nib
from PIL import Image
from scipy import ndimage as ndi
def win(a,c=40,w=400): return (np.clip((a-(c-w/2))/w,0,1)*255).astype(np.uint8)
def apex(a,sx,sz):
    nz=a.shape[2]; top=None
    for z in range(nz-1,nz-900,-5):
        s=a[::2,::2,z]; b=ndi.binary_fill_holes(ndi.binary_opening(s>-300,iterations=2)); lung=(s<-500)&b
        lab,k=ndi.label(lung)
        if k and np.bincount(lab.ravel())[1:].max()*(2*sx)**2>1500: return z
def look(p):
    im=nib.load(f'/root/w/nii/{p}.nii.gz'); a=np.asarray(im.dataobj); sx,sy,sz=im.header.get_zooms()[:3]; nz=a.shape[2]
    za=apex(a,sx,sz); 
    # top of unblanked centre: the highest slice with soft tissue in the midline column block
    mid=(a[200:312,150:400,:]>-200).mean((0,1)); zt=np.where(mid>0.15)[0].max()
    print(p,'apex z',za,'central tissue top z',zt,'mm above apex',(zt-za)*sz,flush=True)
    ax=[]
    for mm in (60,40,20,0,-20,-40,-60,-80,-100,-120,-150,-180):
        z=min(nz-1,za+int(mm/sz)); i=Image.fromarray(win(a[:,:,z].T)).resize((430,430)); ax.append(i)
    M=Image.new('L',(430*4,430*3))
    for i,t in enumerate(ax): M.paste(t,((i%4)*430,(i//4)*430))
    M.save(f'/root/w/img/{p}_ax.png')
for p in sys.argv[1:]: look(p)
