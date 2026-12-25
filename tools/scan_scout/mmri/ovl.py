from gv import *
from scipy import ndimage as ndi
PAL=[(255,80,80),(80,255,80),(90,160,255),(255,220,60),(255,90,255),(80,255,255),(255,160,60),(180,140,255),(200,255,150),(255,180,200)]
def ov(seg,items,out,cols=4,S=460,box=None,grid=False,only=None):
    ts=[]
    for k,view,s in items:
        a=sl(k,view,s); g=seg[:,:,s].T if view=='ax' else seg[:,s,:].T if view=='cor' else seg[s].T; g=g[::-1,::-1]; H,W=a.shape
        b=box or (0,0,1,1); x0,y0,x1,y1=int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H); a=a[y0:y1,x0:x1]; g=g[y0:y1,x0:x1]
        h=int(S*a.shape[0]/a.shape[1]); im=np.array(Image.fromarray(a).resize((S,h),Image.BICUBIC).convert('RGB')); gg=np.array(Image.fromarray(g.astype('uint8')).resize((S,h),Image.NEAREST))
        for i in np.unique(gg):
            if i==0 or (only and i not in only): continue
            m=gg==i; im[m&~ndi.binary_erosion(m)]=PAL[i%10]
        i=Image.fromarray(im); d=ImageDraw.Draw(i)
        if grid:   # tick labels in voxel indices of the SCREEN (col,row)
            f=S/(x1-x0)
            for c in range((x0//10+1)*10,x1,10): d.line([((c-x0)*f,0),((c-x0)*f,h)],fill=(70,70,120)); d.text(((c-x0)*f+1,h-11),str(c),fill=(255,255,0))
            for r in range((y0//10+1)*10,y1,10): d.line([(0,(r-y0)*f),(S,(r-y0)*f)],fill=(70,70,120)); d.text((1,(r-y0)*f),str(r),fill=(255,255,0))
        d.text((30,3),f'{k} {view}{s}',fill=(255,255,255)); ts.append(i)
    h=max(t.size[1] for t in ts); O=Image.new('RGB',(cols*S,-(-len(ts)//cols)*h))
    for j,t in enumerate(ts): O.paste(t,((j%cols)*S,(j//cols)*h))
    O.save(out,quality=88)
