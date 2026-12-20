import SimpleITK as sitk, nibabel as nib, numpy as np, sys
G='/root/w/g/'
def load(n):
    im=nib.load(G+n+'.nii.gz'); a=np.asarray(im.dataobj).astype(np.float32)
    s=sitk.GetImageFromArray(np.transpose(a,(2,1,0)).copy()); s.SetSpacing([float(x) for x in im.header.get_zooms()[:3]]); return s,a
fix,fa=load('t1c')
res={}
for n in sys.argv[1:]:
    mov,ma=load(n)
    mask=sitk.GetImageFromArray(np.transpose(((ma>0)&(fa>np.percentile(fa,60))).astype(np.uint8),(2,1,0)).copy()); mask.CopyInformation(fix)
    R=sitk.ImageRegistrationMethod(); R.SetMetricAsMattesMutualInformation(32); R.SetMetricSamplingStrategy(R.RANDOM); R.SetMetricSamplingPercentage(0.05,1)
    R.SetMetricFixedMask(mask)
    R.SetOptimizerAsRegularStepGradientDescent(1.0,0.01,200); R.SetOptimizerScalesFromPhysicalShift()
    R.SetShrinkFactorsPerLevel([4,2,1]); R.SetSmoothingSigmasPerLevel([2,1,0])
    init=sitk.CenteredTransformInitializer(fix,mov,sitk.Euler3DTransform(),sitk.CenteredTransformInitializerFilter.GEOMETRY)
    R.SetInitialTransform(init,inPlace=False); R.SetInterpolator(sitk.sitkLinear)
    t=R.Execute(fix,mov); p=np.array(t.GetNthTransform(0).GetParameters()) if t.GetName()=='CompositeTransform' else np.array(t.GetParameters())
    print(n,'rot deg',np.degrees(p[:3]).round(2),'shift mm',p[3:].round(2),'metric',round(R.GetMetricValue(),3))
    sitk.WriteTransform(t,G+n+'.tfm')
