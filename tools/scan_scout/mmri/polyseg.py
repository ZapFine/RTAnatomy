"""Shape-based interpolation between polygons drawn on key axial slices. Polygons are in SCREEN voxels (col,row): radiological view, patient's right on the left."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
def ell(cx,cy,rx,ry,n=40):
    t=np.linspace(0,2*np.pi,n,endpoint=False); return [(cx+rx*np.cos(a),cy+ry*np.sin(a)) for a in t]
def rast(polys,W,H):
    if polys and isinstance(polys[0][0],(int,float,np.floating)): polys=[polys]
    im=Image.new('L',(W*4,H*4)); d=ImageDraw.Draw(im)
    for p in polys: d.polygon([((x+.5)*4,(y+.5)*4) for x,y in p],fill=1)
    a=np.asarray(im).reshape(H,4,W,4).mean((1,3))>=.5; return a
def fill(keys,shape,z0=None,z1=None):
    """keys {z: polygon or list of polygons}; z0,z1: lowest and highest slice (copies of the end polygon)"""
    nx,ny,nz=shape; zs=sorted(keys); z0=zs[0] if z0 is None else z0; z1=zs[-1] if z1 is None else z1
    sd={z:(lambda m: ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m))(rast(keys[z],nx,ny)) for z in zs}
    V=np.zeros(shape,bool)
    for z in range(z0,z1+1):
        if z<=zs[0]: s=sd[zs[0]]-(zs[0]-z)*.5
        elif z>=zs[-1]: s=sd[zs[-1]]-(z-zs[-1])*.5
        else:
            i=np.searchsorted(zs,z); a,b=zs[i-1],zs[i]; w=(z-a)/(b-a); s=sd[a]*(1-w)+sd[b]*w
        V[:,:,z]=(s>0)[::-1,::-1].T
    return V
def biggest(m,k=1,minv=30):
    l,n=ndi.label(m); 
    if not n: return m
    sz=np.bincount(l.ravel())[1:]; o=np.argsort(sz)[::-1][:k]; return np.isin(l,[i+1 for i in o if sz[i]>=minv])
