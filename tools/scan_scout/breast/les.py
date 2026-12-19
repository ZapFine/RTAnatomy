import sys, glob, numpy as np, pydicom, nibabel as nib
from scipy import ndimage as ndi
for p in sys.argv[1:]:
    s=pydicom.dcmread(glob.glob(f'/root/w/dcm/{p}/SEG/*.dcm')[0]); a=s.pixel_array
    fr=s.PerFrameFunctionalGroupsSequence; z=np.array([float(f.PlanePositionSequence[0].ImagePositionPatient[2]) for f in fr])
    p0=[float(v) for v in fr[0].PlanePositionSequence[0].ImagePositionPatient]; ps=[float(v) for v in s.SharedFunctionalGroupsSequence[0].PixelMeasuresSequence[0].PixelSpacing]
    im=nib.load(f'/root/w/nii/{p}.nii.gz'); aff=im.affine; nz=im.shape[2]
    lab,k=ndi.label(a); print(p,'pixel',ps,'dz',np.median(np.abs(np.diff(z))),'lesions',k)
    for i in range(1,k+1):
        f,r,c=[v.mean() for v in np.where(lab==i)]; n=(lab==i).sum()
        X=p0[0]+c*ps[1]; Y=p0[1]+r*ps[0]; Z=z[int(round(f))]
        v=np.linalg.inv(aff)@[-X,-Y,Z,1]
        print(f'   n={n} vox={v[:3].round().astype(int)} mm_below_top={(nz-v[2])*0.7:.0f}')
