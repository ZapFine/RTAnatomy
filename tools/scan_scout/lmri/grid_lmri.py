"""Put every series of the MSB-05756 lumbar MRI onto one grid in patient axes (x right, y front, z up), cropped to the spine and its muscles."""
import nibabel as nib, numpy as np, sys
from scipy import ndimage as ndi
N='/root/w/nii/MSB-05756/'; OUT='/root/w/lm/'
SP=np.array([0.75,0.55,0.6]); o=np.array([-69.,-108.,-148.]); W=np.array([150.,134.,288.])
dims=np.round(W/SP).astype(int); G=np.eye(4); G[:3,:3]=np.diag(SP); G[:3,3]=o+SP/2
print('dims',dims)
def put(name, order=1):
    im=nib.load(N+name+'.nii.gz'); a=np.asarray(im.dataobj).astype(np.float32); z=np.array(im.header.get_zooms()[:3])
    R=np.abs(im.affine[:3,:3]/z); ax=R.argmax(0)                 # which grid axis each source axis mostly follows
    s=[(0.5*SP[ax[i]]/z[i] if SP[ax[i]]>z[i]*1.2 else 0) for i in range(3)]   # anti-alias only where the grid is coarser
    if any(s): a=ndi.gaussian_filter(a,s)
    M=np.linalg.inv(im.affine)@G
    out=ndi.affine_transform(a,M[:3,:3],M[:3,3],output_shape=tuple(dims),order=order,mode='nearest')
    cov=ndi.affine_transform(np.ones(a.shape,np.float32),M[:3,:3],M[:3,3],output_shape=tuple(dims),order=0,mode='constant',cval=0)
    # the series has no data beyond half a slice outside its first and last slice
    out[cov<0.5]=0
    return out,cov>0.5
def save(a,n): nib.save(nib.Nifti1Image(a.astype(np.float32),G),OUT+n+'.nii.gz'); print(n,a.shape,round(float((a>0).mean()),2))
if __name__=='__main__':
    for n,o_ in [('401_Sag_T2','t2'),('201_Sag_T1','t1'),('302_sT2_WATER_SAG','t2fs'),('701_Cor_T2','cort2')]:
        a,c=put(n); save(a,o_)
    # axial stacks: lower (sacrum to L3) and upper (L4 to T12). Where they overlap, change over along a plane half way between the two stacks' edges
    for seq,lo,up in [('axt2','501_Ax_T2_200mm','801_Ax_T2_200mm_upper'),('axt1','601_Ax_T1','901_Ax_T1_upper')]:
        L,cl=put(lo); U,cu=put(up)
        # match brightness in the overlap
        both=cl&cu&(L>0)&(U>0); k=np.median(U[both])/np.median(L[both]); print(seq,'gain lower x',round(float(k),3))
        L=L*k
        dl=ndi.distance_transform_edt(cl,sampling=SP); du=ndi.distance_transform_edt(cu,sampling=SP)
        w=np.clip((du-dl)/6.0*0.5+0.5,0,1)          # 0 = lower, 1 = upper, blended over 6 mm
        w[~cl]=1; w[~cu]=0
        out=U*w+L*(1-w); out[~(cl|cu)]=0
        save(out,seq); save(L,seq+'_lo'); save(U,seq+'_up')
