"""Oblique grid in the frame of the axial T2 (tilted ~19 deg about left-right). Array axes: x to patient right? no: +x = RAS x, y = anterior (tilted), z = superior (tilted)."""
import glob,sys,json,os,numpy as np,nibabel as nib
from scipy import ndimage as ndi
AX=nib.load('nii/MSB-06236_268159.nii.gz')
j=AX.affine[:3,1]; k=AX.affine[:3,2]
ey=j/np.linalg.norm(j); ez=k/np.linalg.norm(k); ez=ez-ey*(ez@ey); ez/=np.linalg.norm(ez); ex=np.cross(ey,ez)
R=np.stack([ex,ey,ez],1)
# centre of axial stack
s=AX.shape; c0=AX.affine@np.array([(s[0]-1)/2,(s[1]-1)/2,(s[2]-1)/2,1])
def grid(h,ext):  # ext = ((x0,x1),(y0,y1),(z0,z1)) mm in the rotated frame relative to c0
    n=[int(round((b-a)/h)) for a,b in ext]
    A=np.eye(4); A[:3,:3]=R*h; A[:3,3]=c0[:3]+R@np.array([e[0] for e in ext])
    return A,n
def rs(tag,A,n,order=3,T=np.eye(4)):
    im=nib.load(glob.glob(f'nii/MSB-06236_*{tag}.nii.gz')[0]); d=np.asarray(im.dataobj).astype(np.float32)
    M=np.linalg.inv(im.affine)@T@A
    v=ndi.affine_transform(d,M[:3,:3],M[:3,3],output_shape=n,order=order,mode='constant',cval=0)
    ok=ndi.affine_transform(np.ones(d.shape,np.float32),M[:3,:3],M[:3,3],output_shape=n,order=1,mode='constant',cval=0)>0.99
    v=np.clip(v,0,None); v[~ok]=0; return v,ok
TAGS=dict(ax='268159',sag='618842',cor='843852',t1='inphase',t1w='water',adc='756754',b800='866345',b400='441202')
if __name__=='__main__':
    h=float(sys.argv[1]); names=sys.argv[2].split(',')
    EXT=((-100,100),(-110,105),(-62,62))
    A,n=grid(h,EXT); print('grid',n,'ex',ex,'ey',ey,'ez',ez)
    regs=json.load(open('reg.json')) if os.path.exists('reg.json') else {}
    for nm in names:
        T=np.array(regs[nm]) if nm in regs else np.eye(4)
        v,ok=rs(TAGS[nm],A,n,T=T); nib.save(nib.Nifti1Image(v,A),f'g/o_{nm}_{h}.nii.gz'); np.save(f'g/o_{nm}_ok_{h}.npy',ok); print(nm,ok.mean())
