import numpy as np, nibabel as nib
from scipy import ndimage as ndi
S=np.load('nii/ap_58320.npy'); A=np.load('nii/ap_36745.npy'); C=np.load('nii/ap_94861.npy')
def boxmask(v):
    m=ndi.binary_opening(v==0,np.ones((1,9,9),bool)); m=ndi.binary_dilation(m,np.ones((1,13,13),bool)); return m
bS=boxmask(S); bC=boxmask(C); print('box vox',bS.sum(),bC.sum())
h=0.8; x0,y0,z0=-137.0,-172.0,-726.0; n=(int(315/h),int(325/h),int(374/h)); print(n)
def res(v,order,ax_of,org,step,cval):
    # v[i0,i1,i2]; ax_of[j] = target axis (0=x,1=y,2=z) that stack axis j follows; org/step per stack axis
    # output in target axis order
    perm=[ax_of.index(t) for t in range(3)]; vt=np.transpose(v,perm)  # now axes x,y,z
    o=[org[p] for p in perm]; s=[step[p] for p in perm]; t0=[x0,y0,z0]
    mat=[h/s[i] for i in range(3)]; off=[(t0[i]-o[i])/s[i] for i in range(3)]
    return ndi.affine_transform(vt.astype(np.float32),mat,off,output_shape=n,order=order,mode='constant',cval=cval,output=np.float32)
gA=dict(ax_of=[2,1,0],org=[-726.5,-172.3373,-139.524],step=[2,0.637,0.637])
gS=dict(ax_of=[0,2,1],org=[-137.47049,-351.16644,-197.81729],step=[2,-0.637,0.637])
gC=dict(ax_of=[1,2,0],org=[-112.88379,-351.16644,-165.004],step=[2,-0.637,0.637])
out={}
for nm,v,g,b in [('A',A,gA,None),('S',S,gS,bS),('C',C,gC,bC)]:
    v=np.clip(v,-1024,3071)
    r=res(v,3,cval=-1024,**g); ok=res(np.ones(v.shape,np.float32) if b is None else (~b).astype(np.float32),1,cval=0,**g)>0.999
    out[nm]=(np.clip(r,-1024,3071),ok); print(nm,ok.mean())
vA,oA=out['A']; vS,oS=out['S']; vC,oC=out['C']
# agreement where all valid
allv=oA&oS&oC; body=allv&(vA>-300)
print('mean abs diff A-S',np.abs(vA-vS)[body].mean(),'A-C',np.abs(vA-vC)[body].mean(),'S-C',np.abs(vS-vC)[body].mean())
# fill invalid parts of each with mean of the valid others
num=vA*oA+vS*oS+vC*oC; den=oA.astype(np.float32)+oS+oC; mean=np.where(den>0,num/np.maximum(den,1),-1024).astype(np.float32); del num
anyv=den>0
fill=[np.where(o,v,mean) for v,o in ((vA,oA),(vS,oS),(vC,oC))]
kx=np.fft.fftfreq(n[0],h)[:,None,None]; ky=np.fft.fftfreq(n[1],h)[None,:,None]; kz=np.fft.rfftfreq(n[2],h)[None,None,:]
w=lambda k: np.sinc(k*2.0)**4+1e-3
W=[w(kz),w(kx),w(ky)]
acc=None; ws=None
for f,wi in zip(fill,W):
    F=np.fft.rfftn(f); F*=wi; acc=F if acc is None else acc+F; ws=wi if ws is None else ws+wi
acc/=ws; fused=np.fft.irfftn(acc,s=n).astype(np.float32); del acc
fused=np.where(anyv,fused,-1024)
aff=np.diag([-h,-h,h,1.0]); aff[:3,3]=[-x0,-y0,z0]
for nm,v in [('fused',fused),('axonly',fill[0]),('nvalid',den)]:
    nib.save(nib.Nifti1Image(np.round(v).astype(np.int16),aff),f'nii/ap_{nm}.nii.gz')
np.save('nii/ap_box.npy',~oS)
