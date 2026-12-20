"""Eyes (globes) and lenses by signal on the 3D T1 + contrast (vitreous dark; lens brighter than vitreous) with help from T2 (vitreous bright)."""
import nibabel as nib,numpy as np
from scipy import ndimage as ndi
g=nib.load('/root/w/g2/t1c.nii.gz'); a=np.asarray(g.dataobj).astype(np.float32); SP=0.8
t2=np.asarray(nib.load('/root/w/g2/t2.nii.gz').dataobj).astype(np.float32)
sm=ndi.gaussian_filter(a,1)
out=np.zeros(a.shape,np.uint8); info={}
for side,xr in (('left',(30,110)),('right',(118,200))):      # x index 0 = patient's left
    sub=np.zeros(a.shape,bool); sub[xr[0]:xr[1],185:265,70:125]=True
    dark=(sm<70)&(sm>15)&(ndi.gaussian_filter(t2,1)>450)&sub
    dt=ndi.distance_transform_edt(dark)
    c=np.unravel_index(np.argmax(dt),dt.shape); print(side,'centre',c,'r vox',dt[c], 'val',sm[c])
    vit=np.median(sm[tuple(np.array(c)[:,None]+np.array([[-2,0,2,0,0],[0,-2,0,2,0],[0,0,0,0,2]]))])
    # region grow from the centre: voxels darker than halfway between vitreous and orbital fat, within 15 mm
    zz,yy,xx=np.ogrid[:a.shape[0],:a.shape[1],:a.shape[2]]
    ball=((zz-c[0])**2+(yy-c[1])**2+(xx-c[2])**2)*SP*SP<15**2
    fat=np.percentile(sm[ball&(sm>vit)],80)
    m=ball&(sm<(vit+fat)*0.5)&(sm>8)
    lab,k=ndi.label(m); m=lab==lab[c]
    m=ndi.binary_closing(m,iterations=2)
    for z in range(a.shape[2]): m[:,:,z]=ndi.binary_fill_holes(m[:,:,z])
    m=ndi.binary_opening(m,iterations=1); lab,k=ndi.label(m); m=lab==lab[c]
    print(side,'vit',vit,'fat',fat,'vol ml',m.sum()*SP**3/1000)
    info[side]=(c,m)
np.save('/root/w/g2/eyes.npy',{s:(np.array(info[s][0]),np.argwhere(info[s][1])) for s in info},allow_pickle=True)
