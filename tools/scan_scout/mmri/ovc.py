import sys; sys.path.insert(0,'/home/claude/rt-prostate/tools/test_builder')
import vol,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
from ovl import PAL
def ovc(cid,seg,items,out,cols=2,S=760,box=(0,0,1,1),grid=True,phase=0,win=None):
    C=vol.case(cid,phase); ts=[]
    for view,s in items:
        a=vol.grey(C,view,s) if win is None else np.clip((C['lut'][vol.cut(C['ct'],view,s)].astype('f4')-win[0])/(win[1]-win[0])*255,0,255).astype('u1')
        g=vol.cut(seg,view,s); H,W=a.shape; sx,sy=vol.aspect(C['pix'],view); b=box
        x0,y0,x1,y1=int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H); f=S/(x1-x0); fy=f*sy/sx; h=int((y1-y0)*fy)
        im=np.array(Image.fromarray(a[y0:y1,x0:x1]).resize((S,h),Image.BICUBIC).convert('RGB')); gg=np.array(Image.fromarray(g[y0:y1,x0:x1].astype('u1')).resize((S,h),Image.NEAREST))
        for i in np.unique(gg):
            if i: m=gg==i; im[m&~ndi.binary_erosion(m)]=PAL[i%10]
        i=Image.fromarray(im); d=ImageDraw.Draw(i)
        if grid:
            for c in range((x0//10+1)*10,x1,10): d.line([((c-x0)*f,0),((c-x0)*f,h)],fill=(70,70,120)); d.text(((c-x0)*f+1,h-11),str(c),fill=(255,255,0))
            for r in range((y0//10+1)*10,y1,10): d.line([(0,(r-y0)*fy),(S,(r-y0)*fy)],fill=(70,70,120)); d.text((1,(r-y0)*fy),str(r),fill=(255,255,0))
        d.text((30,3),f'{cid} {view}{s}',fill=(255,255,255)); ts.append(i)
    h=max(t.size[1] for t in ts); O=Image.new('RGB',(cols*S,-(-len(ts)//cols)*h))
    for j,t in enumerate(ts): O.paste(t,((j%cols)*S,(j//cols)*h))
    O.save(out,quality=88)
