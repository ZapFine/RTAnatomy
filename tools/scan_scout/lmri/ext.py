import nibabel as nib, numpy as np, glob, os, json, sys
for f in sorted(glob.glob(f'/root/w/nii/{sys.argv[1]}/*.nii.gz')):
    im=nib.load(f); s=np.array(im.shape[:3]); c=np.array([[i,j,k,1] for i in (0,s[0]-1) for j in (0,s[1]-1) for k in (0,s[2]-1)]).T
    w=(im.affine@c)[:3]; j=json.load(open(f.replace('.nii.gz','.json')))
    print(os.path.basename(f)[:28].ljust(28),'R',w[0].min().round(),w[0].max().round(),'A',w[1].min().round(),w[1].max().round(),'S',w[2].min().round(),w[2].max().round(),'| gap',j.get('SpacingBetweenSlices'),'thk',j.get('SliceThickness'),'TR',j.get('RepetitionTime'),'TE',j.get('EchoTime'),j.get('AcquisitionTime','')[:8], np.round(im.affine[:3,2]/np.linalg.norm(im.affine[:3,2]),2))
j=json.load(open(f.replace('.nii.gz','.json'))); print({k:j.get(k) for k in ['Manufacturer','ManufacturersModelName','MagneticFieldStrength','PatientSex','PatientAge','PatientWeight','BodyPartExamined']})
