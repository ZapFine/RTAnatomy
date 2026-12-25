import SimpleITK as sitk,numpy as np,glob,nibabel as nib,os
os.makedirs('g',exist_ok=True); SP=0.7
fs={'ax':glob.glob('nii/MSB-08309*Ax*.gz')[0],'sag':glob.glob('nii/MSB-08309*Sag*.gz')[0],'cor':glob.glob('nii/MSB-08309*Cor*.gz')[0]}
ims={}
for k,f in fs.items():
    im=sitk.DICOMOrient(sitk.Cast(sitk.ReadImage(f),sitk.sitkFloat32),'LPS')
    sh=[4 if s<3 else 1 for s in im.GetSpacing()]; sm=sitk.Shrink(im,sh); mask=sitk.OtsuThreshold(sm,0,1,200)
    n4=sitk.N4BiasFieldCorrectionImageFilter(); n4.SetMaximumNumberOfIterations([40,40,30]); n4.Execute(sm,mask)
    fld=n4.GetLogBiasFieldAsImage(im); ims[k]=sitk.Cast(im/sitk.Exp(fld),sitk.sitkFloat32)
    lo=np.array(im.TransformContinuousIndexToPhysicalPoint([-.5]*3)); hi=np.array(im.TransformContinuousIndexToPhysicalPoint([s-.5 for s in im.GetSize()])); print(k,lo.round(),hi.round())
a=ims['ax']; c=np.array(a.TransformContinuousIndexToPhysicalPoint([(s-1)/2 for s in a.GetSize()])); print('c',c)
half=np.array([92,95,59.]); n=[int(2*h/SP) for h in half]
ref=sitk.Image(n,sitk.sitkFloat32); ref.SetSpacing([SP]*3); ref.SetOrigin([float(x) for x in c-half])
for k,im in ims.items():
    r=sitk.Resample(im,ref,sitk.Transform(),sitk.sitkBSpline if k!='x' else sitk.sitkLinear,0.0)
    ok=sitk.Resample(sitk.Image(im.GetSize(),sitk.sitkUInt8)+1 if False else sitk.Cast(im*0+1,sitk.sitkFloat32),ref,sitk.Transform(),sitk.sitkNearestNeighbor,0.0)
    v=sitk.GetArrayFromImage(r).transpose(2,1,0)[::-1,::-1]; o=sitk.GetArrayFromImage(ok).transpose(2,1,0)[::-1,::-1]>0
    v=np.clip(v,0,None)*o; nib.save(nib.Nifti1Image(v.astype(np.float32),np.diag([SP]*3+[1.])),f'g/{k}.nii.gz'); np.save(f'g/{k}_ok.npy',o); print(k,v.shape,o.mean())
