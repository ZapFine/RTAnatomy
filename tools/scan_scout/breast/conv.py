import sys, glob, numpy as np, pydicom, nibabel as nib
sys.path.insert(0,'/root/w/py'); from d2n import load
for p in sys.argv[1:]:
    vol,aff,info=load(f'/root/w/dcm/{p}/CT'); print(p,vol.shape,{k:info[k] for k in ('thick','dz','px','kernel','kvp','age','sex','desc','fov','zrange','contrast')},flush=True)
    nib.save(nib.Nifti1Image(vol,aff),f'/root/w/nii/{p}.nii.gz')
    for f in glob.glob(f'/root/w/dcm/{p}/SEG/*.dcm'):
        s=pydicom.dcmread(f); a=s.pixel_array; print('  SEG frames',a.shape,'lesion voxels',int(a.sum()),flush=True)
