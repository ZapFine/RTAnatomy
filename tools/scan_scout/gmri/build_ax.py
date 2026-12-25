import numpy as np,nibabel as nib,json
from scipy import ndimage as ndi
T=nib.load('g/o_ax_0.75.nii.gz'); v=T.get_fdata().astype(np.float32); v/=np.percentile(v[v>0],99.5)
sm=ndi.gaussian_filter(v,(0.8,0.8,0.3))
ts=np.asarray(nib.load('ts/ax_total.nii').dataobj)
tr=np.asarray(nib.load('g/tract_try.nii.gz').dataobj)==1
X,Y,Z=np.indices(v.shape)
L=[('uterus_body_mr','Uterus: body and fundus (draft)','Organs','core','#e879f9'),
   ('endometrium_mr','Endometrium (draft)','Organs','core','#fbcfe8'),
   ('cervix_mr','Cervix (draft)','Organs','core','#c084fc'),
   ('vagina_mr','Vagina (draft)','Organs','core','#f472b6'),
   ('urinary_bladder_fmr','Bladder','Organs','core','#fde68a'),
   ('rectum_fmr','Rectum (with the tumour)','Organs','core','#a16207'),
   ('sigmoid_colon_fmr','Sigmoid colon','Organs','sup','#ca8a04'),
   ('small_bowel','Small bowel','Organs','exp',None),
   ('sacrum','Sacrum and coccyx','Bones','core',None),
   ('hip_right','Right hip bone','Bones','core',None),('hip_left','Left hip bone','Bones','core',None),
   ('femur_right','Right femur (head and neck)','Bones','sup',None),('femur_left','Left femur (head and neck)','Bones','sup',None),
   ('external_iliac_artery_right','Right external iliac artery','Vessels','sup',None),('external_iliac_artery_left','Left external iliac artery','Vessels','sup',None),
   ('external_iliac_vein_right','Right external iliac vein','Vessels','sup',None),('external_iliac_vein_left','Left external iliac vein','Vessels','sup',None),
   ('iliopsoas_right','Right iliopsoas','Muscles','sup',None),('iliopsoas_left','Left iliopsoas','Muscles','sup',None),
   ('gluteus_maximus_right','Right gluteus maximus','Muscles','exp',None),('gluteus_maximus_left','Left gluteus maximus','Muscles','exp',None),
   ('gluteus_medius_right','Right gluteus medius','Muscles','exp',None),('gluteus_medius_left','Left gluteus medius','Muscles','exp',None),
   ('gluteus_minimus_right','Right gluteus minimus','Muscles','exp',None),('gluteus_minimus_left','Left gluteus minimus','Muscles','exp',None)]
ID={l[0]:i+1 for i,l in enumerate(L)}
S=np.zeros(v.shape,np.uint8)
TSK={'small_bowel':13,'sacrum':18,'hip_left':38,'hip_right':39,'femur_left':36,'femur_right':37,'external_iliac_artery_left':26,'external_iliac_artery_right':27,
     'external_iliac_vein_left':28,'external_iliac_vein_right':29,'gluteus_maximus_left':40,'gluteus_maximus_right':41,'gluteus_medius_left':42,'gluteus_medius_right':43,
     'gluteus_minimus_left':44,'gluteus_minimus_right':45,'iliopsoas_left':48,'iliopsoas_right':49}
for k,t in TSK.items(): S[ts==t]=ID[k]
# bladder: TS bladder, minus the tract
bl=(ts==16)&~tr; bl=ndi.binary_opening(bl,iterations=1); S[bl]=ID['urinary_bladder_fmr']
# colon: TS colon minus tract; drop small bits; split rectum / sigmoid
col=(ts==15)&~tr; lab,n=ndi.label(col); sz=ndi.sum(col,lab,range(1,n+1)); col=np.isin(lab,[i+1 for i,q in enumerate(sz) if q>800])
rect=col&(Z<120)
lab,n=ndi.label(rect); sz=ndi.sum(rect,lab,range(1,n+1)); rect=lab==(np.argmax(sz)+1)
S[col&~rect]=ID['sigmoid_colon_fmr']; S[rect]=ID['rectum_fmr']
# tract split
cy=152+(Z-62)*0.72; cerv=tr&(Z>=61)&(Z<=88)&(Y<=cy+22)
vag=tr&(Z<=60)
body=tr&~cerv&~vag
inner=ndi.binary_erosion(body,iterations=2)
endo=inner&(sm>0.47); endo=ndi.binary_opening(endo,iterations=1)
lab,n=ndi.label(endo); 
if n: sz=ndi.sum(endo,lab,range(1,n+1)); endo=lab==(np.argmax(sz)+1)
S[body]=ID['uterus_body_mr']; S[endo]=ID['endometrium_mr']; S[cerv]=ID['cervix_mr']; S[vag]=ID['vagina_mr']
for k in ['uterus_body_mr','endometrium_mr','cervix_mr','vagina_mr','urinary_bladder_fmr','rectum_fmr','sigmoid_colon_fmr']:
    print(k,'%.1f cc'%((S==ID[k]).sum()*0.75**3/1000))
nib.save(nib.Nifti1Image(S,T.affine),'g/seg_ax.nii.gz'); json.dump(L,open('g/labels_ax.json','w'))
