"""Uterus, cervix and vagina on the axial T2 grid: rough polygons on key slices, shape-interpolated, cut to non-fat tissue."""
import numpy as np,nibabel as nib,json,sys
from scipy import ndimage as ndi
from skimage.draw import polygon as pg
POLY={}
def ell(cx,cy,rx,ry,n=16):
    import math
    return [(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n)) for i in range(n)]
POLY.update({27:ell(141,181,15,12),34:ell(140,184,16,12),41:ell(140,184,22,15),48:ell(140,182,25,18),55:ell(140,174,28,24),62:ell(135,170,30,25),
 69:ell(137,163,36,29),76:ell(140,165,28,25),
 84:[(108,140),(162,140),(166,165),(166,190),(180,200),(180,236),(100,236),(100,190),(106,165)],
 90:[(114,138),(160,138),(165,165),(166,190),(180,200),(180,234),(112,234),(112,180)],
 97:[(116,140),(164,140),(170,175),(184,205),(184,234),(110,234),(112,180)],
 104:[(114,150),(170,150),(178,190),(186,238),(106,238),(112,190)],
 111:[(100,182),(180,182),(190,205),(186,240),(100,240),(96,210)],
 118:[(98,178),(176,178),(190,200),(186,240),(100,240),(94,205)],
 125:[(108,180),(170,180),(180,200),(178,240),(110,240),(104,205)],
 132:[(120,198),(162,198),(168,215),(165,240),(122,240),(116,215)],
 137:ell(142,226,16,14)})
def build(shape):
    zs=sorted(POLY); sd={}
    for z in zs:
        m=np.zeros(shape[:2],bool); p=np.array(POLY[z]); rr,cc=pg(p[:,0],p[:,1],shape[:2]); m[rr,cc]=1
        sd[z]=ndi.distance_transform_edt(~m)-ndi.distance_transform_edt(m)
    out=np.zeros(shape,bool)
    for a,b in zip(zs[:-1],zs[1:]):
        for z in range(a,b+1):
            t=(z-a)/(b-a); out[:,:,z]=((1-t)*sd[a]+t*sd[b])<0
    return out
if __name__=='__main__':
    T=nib.load('g/o_ax_0.75.nii.gz'); v=T.get_fdata().astype(np.float32); v/=np.percentile(v[v>0],99.5)
    P=build(v.shape)
    sm=ndi.gaussian_filter(v,(1,1,0.4))
    # fat threshold from fat in the ischioanal fossae / pelvic fat: use sample
    print('percentiles in polygon',np.percentile(sm[P],[10,30,50,70,90]))
    np.save('g/tract_poly.npy',P)
