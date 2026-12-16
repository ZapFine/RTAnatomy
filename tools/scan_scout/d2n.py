import sys, os, glob, numpy as np, pydicom, nibabel as nib
def load(d):
    fs=glob.glob(os.path.join(d,'*.dcm'))
    ds=[pydicom.dcmread(f) for f in fs]
    ds=[x for x in ds if hasattr(x,'ImagePositionPatient')]
    ds.sort(key=lambda x: float(x.ImagePositionPatient[2]))
    z=np.array([float(x.ImagePositionPatient[2]) for x in ds]); dz=np.diff(z)
    h=ds[0]
    info=dict(n=len(ds),thick=float(getattr(h,'SliceThickness',0)),dz=float(np.median(dz)),dzmin=float(dz.min()),dzmax=float(dz.max()),px=[float(v) for v in h.PixelSpacing],kernel=str(getattr(h,'ConvolutionKernel','')),kvp=str(getattr(h,'KVP','')),mA=str(getattr(h,'XRayTubeCurrent','')),contrast=str(getattr(h,'ContrastBolusAgent','')),model=str(getattr(h,'ManufacturerModelName','')),age=str(getattr(h,'PatientAge','')),sex=str(getattr(h,'PatientSex','')),desc=str(getattr(h,'SeriesDescription','')),study=str(getattr(h,'StudyDescription','')),orient=[float(v) for v in h.ImageOrientationPatient],fov=str(getattr(h,'ReconstructionDiameter','')),zrange=[float(z[0]),float(z[-1])],burned=str(getattr(h,'BurnedInAnnotation','')))
    vol=np.stack([x.pixel_array.astype(np.float32)*float(getattr(x,'RescaleSlope',1))+float(getattr(x,'RescaleIntercept',0)) for x in ds],-1).astype(np.int16)  # [row(y),col(x),z]
    vol=vol.transpose(1,0,2)  # x,y,z ; x=LPS L+, y=P+
    aff=np.diag([-info['px'][1],-info['px'][0],info['dz'],1.0])  # LPS->RAS
    p=h.ImagePositionPatient; aff[0,3]=-float(p[0]); aff[1,3]=-float(p[1]); aff[2,3]=float(p[2])
    return vol,aff,info
if __name__=='__main__':
    vol,aff,info=load(sys.argv[1]); print(info, vol.shape)
    nib.save(nib.Nifti1Image(vol,aff),sys.argv[2])
