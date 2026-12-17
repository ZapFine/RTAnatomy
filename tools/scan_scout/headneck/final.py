import numpy as np, nibabel as nib, json, gzip, base64
from scipy import ndimage as ndi
SITE='/home/claude/rtanatomy/site'; OUT='/root/w/out'; ID='headneck'
im=nib.load('nii/hn_ct.nii.gz'); ct=np.asarray(im.dataobj); s=np.asarray(nib.load('seg/hn_merged.nii.gz').dataobj).copy(); K=json.load(open('seg/k2id_raw.json'))
# tidy: skull = largest piece; stray skull pieces next to the mandible join it, others go
sk=s==K['skull_hn']; lab,k=ndi.label(sk); sz=np.bincount(lab.ravel()); sz[0]=0; main=lab==sz.argmax()
near=ndi.binary_dilation(s==K['mandible'],iterations=3)
s[sk&~main&near]=K['mandible']; s[sk&~main&~near]=0
bone=ndi.binary_closing(ct>110,iterations=2)|(ct>110); m=(s==K['skull_hn'])&~bone; s[m]=0; print('skull trimmed',int(m.sum()))
# hyoid: all pieces of the TS hyoid (body and both horns)
from totalsegmentator.map_to_binary import class_map
B=np.asarray(nib.load('seg/headneck_bones_vessels.nii.gz').dataobj); bi={v:k for k,v in class_map['headneck_bones_vessels'].items()}
hy=B==bi['hyoid']; lab,k=ndi.label(hy); sz=np.bincount(lab.ravel()); sz[0]=0; hy=np.isin(lab,[i for i in range(1,k+1) if sz[i]>=40]); s[hy]=K['hyoid']
# nothing in air outside airway/lung labels, nothing in the blanked face box or outside the body
air_ok=[K[k] for k in ['larynx_air','nasopharynx','oropharynx','hypopharynx','nasal_cavity_right','nasal_cavity_left','auditory_canal_right','auditory_canal_left','trachea','lung_apex_right','lung_apex_left']]
s[(ct<=-1000)&~np.isin(s,air_ok)]=0
o=ndi.binary_opening(ct==-1024,iterations=3); lab,k=ndi.label(o); edge=np.zeros(ct.shape,bool); edge[0]=edge[-1]=True; edge[:,0]=edge[:,-1]=True; edge[:,:,-1]=True
outside=np.isin(lab,np.unique(lab[edge&o])); outside=ndi.binary_dilation(outside,iterations=3)&(ct==-1024); s[outside&~np.isin(s,[K['lung_apex_right'],K['lung_apex_left'],K['trachea']])]=0; print('outside frac',outside.mean())
# remove specks: per label keep pieces >= 5% of the largest (bilateral/multi-part safe)
for key,i in K.items():
    m=s==i
    if not m.any(): continue
    lab,k=ndi.label(m)
    if k>1:
        sz=np.bincount(lab.ravel()); sz[0]=0; drop=np.isin(lab,[j for j in range(1,k+1) if sz[j]<max(8,0.05*sz.max())]); s[drop]=0
D=[ # key, name, cat, tier
('skull_hn','Skull and skull base','Bones','core'),('mandible','Mandible','Bones','core'),('hyoid','Hyoid bone','Bones','core'),
('vertebrae_C1','C1 vertebra (atlas)','Bones','core'),('vertebrae_C2','C2 vertebra (axis)','Bones','core'),('cvertebra_C3','C3 vertebra','Bones','sup'),('cvertebra_C4','C4 vertebra','Bones','sup'),('cvertebra_C5','C5 vertebra','Bones','sup'),('cvertebra_C6','C6 vertebra','Bones','sup'),('cvertebra_C7','C7 vertebra','Bones','sup'),
('tvertebra_T1','T1 vertebra','Bones','exp'),('tvertebra_T2','T2 vertebra','Bones','exp'),('tvertebra_T3','T3 vertebra','Bones','exp'),('tvertebra_T4','T4 vertebra','Bones','exp'),
('clavicula_right','Right clavicle','Bones','core'),('clavicula_left','Left clavicle','Bones','core'),('sternum','Sternum (manubrium)','Bones','core'),
('rib_right_1','Right first rib','Bones','sup'),('rib_left_1','Left first rib','Bones','sup'),('rib_right_2','Right 2nd rib','Bones','exp'),('rib_left_2','Left 2nd rib','Bones','exp'),('scapula_right','Right scapula','Bones','exp'),('scapula_left','Left scapula','Bones','exp'),
('styloid_right','Right styloid process','Bones','sup'),('styloid_left','Left styloid process','Bones','sup'),
('parotid_gland_right','Right parotid gland (draft)','Organs','core'),('parotid_gland_left','Left parotid gland (draft)','Organs','core'),
('submandibular_gland_right','Right submandibular gland','Organs','core'),('submandibular_gland_left','Left submandibular gland','Organs','core'),('thyroid_gland','Thyroid','Organs','core'),
('nasopharynx','Nasopharynx (airway)','Organs','core'),('oropharynx','Oropharynx (airway)','Organs','core'),('hypopharynx','Hypopharynx (airway, draft)','Organs','core'),
('soft_palate','Soft palate','Organs','core'),('tongue','Tongue','Organs','core'),
('thyroid_cartilage','Thyroid cartilage','Organs','core'),('cricoid_cartilage','Cricoid cartilage','Organs','core'),('larynx_air','Laryngeal airway','Organs','core'),
('trachea','Trachea','Organs','core'),('esophagus','Oesophagus','Organs','core'),
('cyst_hn','Tongue base cyst (not normal)','Organs','core'),
('nasal_cavity_right','Right nasal cavity (back part)','Organs','sup'),('nasal_cavity_left','Left nasal cavity (back part)','Organs','sup'),('auditory_canal_right','Right external ear canal','Organs','sup'),('auditory_canal_left','Left external ear canal','Organs','sup'),
('lung_apex_right','Right lung apex','Organs','sup'),('lung_apex_left','Left lung apex','Organs','sup'),
('spinal_cord','Spinal cord','Nervous system','core'),('brain','Brain and brainstem','Nervous system','core'),
('optic_nerve_right','Right optic nerve (back part)','Nervous system','sup'),('optic_nerve_left','Left optic nerve (back part)','Nervous system','sup'),
('common_carotid_artery_right','Right common carotid artery','Vessels','core'),('common_carotid_artery_left','Left common carotid artery','Vessels','core'),
('internal_carotid_artery_right','Right internal carotid artery','Vessels','core'),('internal_carotid_artery_left','Left internal carotid artery','Vessels','core'),
('internal_jugular_vein_right','Right internal jugular vein','Vessels','core'),('internal_jugular_vein_left','Left internal jugular vein','Vessels','core'),
('subclavian_artery_right','Right subclavian artery','Vessels','sup'),('subclavian_artery_left','Left subclavian artery','Vessels','sup'),
('brachiocephalic_trunk','Brachiocephalic trunk','Vessels','sup'),('brachiocephalic_vein_right','Right brachiocephalic vein','Vessels','sup'),('brachiocephalic_vein_left','Left brachiocephalic vein','Vessels','sup'),
('sternocleidomastoid_right','Right sternocleidomastoid','Muscles','core'),('sternocleidomastoid_left','Left sternocleidomastoid','Muscles','core'),
('pharyngeal_constrictors','Pharyngeal constrictor muscles','Muscles','core'),
('masseter_right','Right masseter','Muscles','core'),('masseter_left','Left masseter','Muscles','core'),
('medial_pterygoid_right','Right medial pterygoid','Muscles','core'),('medial_pterygoid_left','Left medial pterygoid','Muscles','core'),
('lateral_pterygoid_right','Right lateral pterygoid','Muscles','core'),('lateral_pterygoid_left','Left lateral pterygoid','Muscles','core'),
('digastric_right','Right digastric (anterior belly)','Muscles','core'),('digastric_left','Left digastric (anterior belly)','Muscles','core'),
('trapezius_right','Right trapezius','Muscles','core'),('trapezius_left','Left trapezius','Muscles','core'),
('anterior_scalene_right','Right anterior scalene','Muscles','core'),('anterior_scalene_left','Left anterior scalene','Muscles','core'),
('prevertebral_right','Right prevertebral muscles (longus colli and capitis)','Muscles','core'),('prevertebral_left','Left prevertebral muscles (longus colli and capitis)','Muscles','core'),
('middle_scalene_right','Right middle scalene','Muscles','sup'),('middle_scalene_left','Left middle scalene','Muscles','sup'),('posterior_scalene_right','Right posterior scalene','Muscles','sup'),('posterior_scalene_left','Left posterior scalene','Muscles','sup'),
('levator_scapulae_right','Right levator scapulae','Muscles','sup'),('levator_scapulae_left','Left levator scapulae','Muscles','sup'),
('temporalis_right','Right temporalis','Muscles','sup'),('temporalis_left','Left temporalis','Muscles','sup'),
('autochthon_right','Right deep neck extensors (semispinalis, splenius, multifidus)','Muscles','sup'),('autochthon_left','Left deep neck extensors (semispinalis, splenius, multifidus)','Muscles','sup'),
('platysma_right','Right platysma','Muscles','exp'),('platysma_left','Left platysma','Muscles','exp'),('sternothyroid_right','Right sternothyroid','Muscles','exp'),('sternothyroid_left','Left sternothyroid','Muscles','exp'),('thyrohyoid_right','Right thyrohyoid','Muscles','exp'),('thyrohyoid_left','Left thyrohyoid','Muscles','exp'),
]
K={(k.replace('vertebrae_','cvertebra_') if k[-2:] in ('C3','C4','C5','C6','C7') else k.replace('vertebrae_T','tvertebra_T')):v for k,v in K.items()}
assert set(k for k,*_ in D)==set(K), set(K)^set(k for k,*_ in D)
new=np.zeros(s.shape,np.uint8)
for i,(k,*_) in enumerate(D,1): new[s==K[k]]=i
# viewer order: x to patient right, y to anterior, z up
ctv=ct[::-1,::-1]; sgv=new[::-1,::-1]
lut=np.array(json.load(open(f'{SITE}/gyn_case.json'))['lut']); edges=(lut[1:]+lut[:-1])/2
idx=np.searchsorted(edges,ctv.ravel()).reshape(ctv.shape).astype(np.uint8)
pix=(0.8,0.8,0.8)
def b64(a):
    n=nib.Nifti1Image(np.ascontiguousarray(a),np.diag([*pix,1.0])); n.header.set_data_dtype(np.uint8); n.header.set_zooms(pix)
    return base64.b64encode(gzip.compress(n.to_bytes(),9)).decode()
c=b64(idx); g=b64(sgv); print('ct b64 MB',len(c)/1e6,'seg MB',len(g)/1e6,idx.shape)
P=14500000; names=[]
for i in range(0,len(c),P):
    n=f'{ID}_ct_part{i//P:02d}.txt'; open(f'{OUT}/{n}','w').write(c[i:i+P]); names.append(n)
open(f'{OUT}/{ID}_seg.b64.txt','w').write(g)
L=[]; cnt=np.bincount(sgv.ravel(),minlength=len(D)+1)
for i,(k,name,cat,tier) in enumerate(D,1):
    if cnt[i]==0: print('EMPTY',k); continue
    pts=np.array(np.where(sgv==i)).T; cen=pts.mean(0); p=pts[np.argmin(((pts-cen)**2).sum(1))]
    L.append(dict(id=i,key=k,name=name,cat=cat,f=[round((p[j]+0.5)/sgv.shape[j],4) for j in range(3)],tier=tier))
    print(i,k,int(cnt[i]),round(cnt[i]*0.512/1000,1),'ml')
json.dump(L,open(f'{OUT}/{ID}_labels.json','w'))
json.dump(dict(ct=names,seg=[f'{ID}_seg.b64.txt'],phases=None,labels=f'{ID}_labels.json',lut=lut.tolist(),dims=list(map(int,idx.shape)),mm=0.8,fig=[6,32]),open(f'{OUT}/{ID}_case.json','w'))
nib.save(nib.Nifti1Image(new,im.affine),'seg/hn_final.nii.gz'); json.dump({k:i for i,(k,*_) in enumerate(D,1)},open('seg/k2id.json','w'))
