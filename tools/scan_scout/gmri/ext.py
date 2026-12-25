import glob,nibabel as nib,numpy as np
for f in ['268159','618842','843852','inphase','756754']:
    im=nib.load(glob.glob(f'nii/MSB-06236_*{f}.nii.gz')[0]); s=im.shape
    c=np.array([[i,j,k,1] for i in (0,s[0]-1) for j in (0,s[1]-1) for k in (0,s[2]-1)]).T
    w=(im.affine@c)[:3]
    print(f, 'x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%(w[0].min(),w[0].max(),w[1].min(),w[1].max(),w[2].min(),w[2].max()))
