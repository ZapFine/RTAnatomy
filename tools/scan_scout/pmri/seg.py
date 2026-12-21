import pydicom,glob,numpy as np,nibabel as nib
T=nib.load('nii/Prostate-MRI-US-Biopsy-0486.nii.gz'); inv=np.linalg.inv(T.affine)
for f in glob.glob('d486/SEG_*/*.dcm'):
    ds=pydicom.dcmread(f); px=ds.pixel_array
    if px.ndim==2: px=px[None]
    out=np.zeros(T.shape,np.uint8); print(f.split('/')[1][:30], ds.SeriesDescription, px.shape, [s.SegmentLabel for s in ds.SegmentSequence])
    ps=ds.SharedFunctionalGroupsSequence[0].PixelMeasuresSequence[0].PixelSpacing
    for i,fg in enumerate(ds.PerFrameFunctionalGroupsSequence):
        ipp=np.array(fg.PlanePositionSequence[0].ImagePositionPatient,float)
        seg=fg.SegmentIdentificationSequence[0].ReferencedSegmentNumber
        ori=np.array(ds.SharedFunctionalGroupsSequence[0].PlaneOrientationSequence[0].ImageOrientationPatient,float)
        r,c=np.nonzero(px[i])
        if len(r)==0: continue
        P=ipp[None]+c[:,None]*ori[None,:3]*float(ps[1])+r[:,None]*ori[None,3:]*float(ps[0])
        P[:,:2]*=-1
        v=np.rint((inv@np.c_[P,np.ones(len(P))].T)[:3].T).astype(int)
        ok=(v>=0).all(1)&(v<np.array(T.shape)).all(1); v=v[ok]
        out[v[:,0],v[:,1],v[:,2]]=seg
    nm=ds.SeriesDescription.replace(' ','_')
    nib.save(nib.Nifti1Image(out,T.affine),f'nii/seg_{nm}.nii.gz'); print(nm,(out>0).sum(), np.unique(out))
