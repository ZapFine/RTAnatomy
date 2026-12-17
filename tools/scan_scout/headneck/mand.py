import numpy as np, nibabel as nib
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
T=np.asarray(nib.load('seg/total.nii.gz').dataobj); ti={v:k for k,v in class_map['total'].items()}
im=nib.load('nii/hn_ct.nii.gz'); ct=np.asarray(im.dataobj)
sk=T==ti['skull']
for thr,it in [(250,0),(350,0),(450,0),(350,1),(600,0)]:
    b=sk&(ct>thr); b=ndi.binary_erosion(b,iterations=it) if it else b
    lab,k=ndi.label(b)
    ms=np.unique(lab[:,:,:228][b[:,:,:228]]); cs=np.unique(lab[:,:,310:][b[:,:,310:]])
    sz=np.bincount(lab.ravel())
    m=ms[np.argmax(sz[ms])]; c=cs[np.argmax(sz[cs])]
    print(thr,it,'mand comp',m,sz[m],'cran comp',c,sz[c], 'z range mand',np.where((lab==m).any((0,1)))[0][[0,-1]])
    if m!=c:
        mm=lab==m; cc=lab==c
        dm=ndi.distance_transform_edt(~mm); dc=ndi.distance_transform_edt(~cc)
        mand=sk&(dm<dc)&(dm<6); 
        mand=ndi.binary_opening(mand,iterations=1)|mm
        lab2,k2=ndi.label(mand); s2=np.bincount(lab2.ravel()); s2[0]=0; mand=lab2==s2.argmax()
        print('mandible vox',mand.sum(),[(int(w.min()),int(w.max())) for w in np.where(mand)])
        nib.save(nib.Nifti1Image(mand.astype(np.uint8),im.affine),'seg/mandible.nii.gz'); break
