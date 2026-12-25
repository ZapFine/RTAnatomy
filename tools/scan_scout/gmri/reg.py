import SimpleITK as sitk,numpy as np,nibabel as nib,json,sys
h='1.0'
def img(nm):
    im=nib.load(f'g/o_{nm}_{h}.nii.gz'); v=im.get_fdata().astype(np.float32)
    s=sitk.GetImageFromArray(np.transpose(v,(2,1,0)).copy()); s.SetSpacing((1.0,1.0,1.0)); return s,v
F,fv=img('ax'); okF=np.load(f'g/o_ax_ok_{h}.npy')
out={}
for nm in sys.argv[1].split(','):
    M,mv=img(nm); okM=np.load(f'g/o_{nm}_ok_{h}.npy')
    m=okF&okM; m[:40]=0; m[-40:]=0  # central x
    m[:, :50]=0; m[:,-50:]=0
    mk=sitk.GetImageFromArray(np.transpose(m,(2,1,0)).astype(np.uint8).copy()); mk.SetSpacing((1,1,1))
    R=sitk.ImageRegistrationMethod(); R.SetMetricAsMattesMutualInformation(32); R.SetMetricFixedMask(mk)
    R.SetMetricSamplingStrategy(R.RANDOM); R.SetMetricSamplingPercentage(0.2,1)
    R.SetOptimizerAsRegularStepGradientDescent(2.0,0.01,200); R.SetOptimizerScalesFromPhysicalShift()
    R.SetInterpolator(sitk.sitkLinear); R.SetShrinkFactorsPerLevel([4,2,1]); R.SetSmoothingSigmasPerLevel([2,1,0])
    tx=sitk.CenteredTransformInitializer(F,M,sitk.Euler3DTransform(),sitk.CenteredTransformInitializerFilter.GEOMETRY)
    R.SetInitialTransform(tx,inPlace=True); R.Execute(F,M)
    print(nm,'angles deg',np.round(np.degrees(tx.GetAngleX()),2),np.round(np.degrees(tx.GetAngleY()),2),np.round(np.degrees(tx.GetAngleZ()),2),'shift mm',np.round(tx.GetTranslation(),2),'metric',R.GetMetricValue())
    out[nm]=dict(params=list(tx.GetParameters()),center=list(tx.GetCenter()))
json.dump(out,open('reg_raw.json','w'))
