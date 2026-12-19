import sys, numpy as np, nibabel as nib
from PIL import Image
def win(a,c=40,w=400): return (np.clip((a-(c-w/2))/w,0,1)*255).astype(np.uint8)
def look(p,H=430):
    im=nib.load(f'/root/w/nii/{p}.nii.gz'); a=np.asarray(im.dataobj); sx,sy,sz=im.header.get_zooms()[:3]
    nz=a.shape[2]; n=int(H/sz); sub=a[:,:,nz-n:]
    body=sub[150:360,:,n//2:n//2+1]>-300; ys=np.where(body.any((0,2)))[0]; cy=(ys[0]+ys[-1])//2
    def rs(img,f): i=Image.fromarray(img); return i.resize((int(i.width*0.7),int(i.height*f*0.7)))
    tiles=[rs(win(sub[:,y,::-1].T),sz/sx) for y in (cy-int(60/sy),cy-int(20/sy),cy+int(30/sy))]
    ax=[Image.fromarray(win(a[:,:,nz-1-int(mm/sz)].T)).resize((358,358)) for mm in (70,110,150,190,230,270)]
    W=sum(t.width for t in tiles); Hh=tiles[0].height
    M=Image.new('L',(max(W,358*3),Hh+716)); x=0
    for t in tiles: M.paste(t,(x,0)); x+=t.width
    for i,t in enumerate(ax): M.paste(t,((i%3)*358,Hh+(i//3)*358))
    M.save(f'/root/w/img/{p}.png'); print(p,M.size)
for p in sys.argv[1:]: look(p)
