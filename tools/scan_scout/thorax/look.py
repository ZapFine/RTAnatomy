import sys, numpy as np, nibabel as nib
from PIL import Image
def win(a,c,w): return (np.clip((a-(c-w/2))/w,0,1)*255).astype(np.uint8)
def montage(path,out,c=40,w=400):
    im=nib.load(path); a=np.asarray(im.dataobj); sx,sy,sz=im.header.get_zooms()[:3]
    nx,ny,nz=a.shape
    body=(a[:,:,::8]>-300); xs=np.where(body.any((1,2)))[0]; ys=np.where(body.any((0,2)))[0]
    cx=(xs[0]+xs[-1])//2; cy=(ys[0]+ys[-1])//2
    def rs(img,fy): 
        im=Image.fromarray(img); return im.resize((int(im.width*0.6),int(im.height*fy*0.6)))
    cor=rs(win(a[:,cy,::-1].T,c,w),sz/sx); cor2=rs(win(a[:,cy-int(40/sy),::-1].T,c,w),sz/sx); sag=rs(win(a[cx,:,::-1].T,c,w),sz/sy)
    lungc=rs(win(a[:,cy,::-1].T,-600,1500),sz/sx)
    W=cor.width+cor2.width+sag.width+lungc.width; H=max(cor.height,sag.height)
    M=Image.new('L',(W,H)); x=0
    for i in (cor,cor2,sag,lungc): M.paste(i,(x,0)); x+=i.width
    M.save(out+'_cs.png'); print(a.shape,(sx,sy,sz),M.size)
if __name__=='__main__': montage(sys.argv[1],sys.argv[2])
