"""Label map for `thorax` on the 1 mm working grid from TotalSegmentator (total + two neck tasks), airway.py and vessels.py."""
import numpy as np, nibabel as nib, json
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
W='/root/w'
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj)
t=np.asarray(nib.load(f'{W}/seg/w_total.nii.gz').dataobj); T={v:k for k,v in class_map['total'].items()}
B=np.asarray(nib.load(f'{W}/seg/w_headneck_bones_vessels.nii.gz').dataobj); BI={v:k for k,v in class_map['headneck_bones_vessels'].items()}
M=np.asarray(nib.load(f'{W}/seg/w_headneck_muscles.nii.gz').dataobj); MI={v:k for k,v in class_map['headneck_muscles'].items()}
V=np.asarray(nib.load(f'{W}/seg/w_vessels.nii.gz').dataobj); air=np.asarray(nib.load(f'{W}/seg/w_airway.nii.gz').dataobj)>0
CAR=169
D=[ # key, name, cat, tier, source
('lung_upper_lobe_right','Right upper lobe','Organs','core'),('lung_middle_lobe_right','Right middle lobe','Organs','core'),('lung_lower_lobe_right','Right lower lobe','Organs','core'),
('lung_upper_lobe_left','Left upper lobe (with lingula)','Organs','core'),('lung_lower_lobe_left','Left lower lobe','Organs','core'),
('heart_thorax','Heart','Organs','core'),('trachea_thorax','Trachea','Organs','core'),
('main_bronchus_right','Right main bronchus and lobar bronchi','Organs','core'),('main_bronchus_left','Left main bronchus and lobar bronchi','Organs','core'),
('esophagus_thorax','Oesophagus','Organs','core'),('thyroid_gland','Thyroid','Organs','core'),
('cricoid_cartilage','Cricoid cartilage','Organs','core'),('thyroid_cartilage','Thyroid cartilage (lower edge)','Organs','exp'),('larynx_air','Laryngeal airway (lower part)','Organs','exp'),
('liver','Liver (dome)','Organs','sup'),('stomach','Stomach','Organs','sup'),('spleen','Spleen','Organs','sup'),
('ascending_aorta','Ascending aorta','Vessels','core'),('aortic_arch','Aortic arch','Vessels','core'),('descending_aorta','Descending thoracic aorta','Vessels','core'),
('pulmonary_artery','Pulmonary trunk and arteries (draft)','Vessels','core'),('superior_vena_cava_thorax','Superior vena cava','Vessels','core'),
('brachiocephalic_vein_right','Right brachiocephalic vein','Vessels','core'),('brachiocephalic_vein_left','Left brachiocephalic vein','Vessels','core'),
('brachiocephalic_trunk','Brachiocephalic trunk','Vessels','core'),
('common_carotid_artery_right','Right common carotid artery','Vessels','core'),('common_carotid_artery_left','Left common carotid artery','Vessels','core'),
('subclavian_artery_right','Right subclavian artery','Vessels','core'),('subclavian_artery_left','Left subclavian artery','Vessels','core'),
('internal_jugular_vein_right','Right internal jugular vein','Vessels','core'),('internal_jugular_vein_left','Left internal jugular vein','Vessels','core'),
('pulmonary_vein','Pulmonary veins (central parts)','Vessels','sup'),('atrial_appendage_left','Left atrial appendage','Organs','exp'),('vena_cava_inferior_thorax','Inferior vena cava','Vessels','sup'),
('spinal_cord','Spinal cord','Nervous system','core'),
('sternum','Sternum','Bones','core'),('clavicula_right','Right clavicle','Bones','core'),('clavicula_left','Left clavicle','Bones','core'),
('rib_right_1','Right first rib','Bones','core'),('rib_left_1','Left first rib','Bones','core'),
]+[(f'rib_{s}_{i}',f'{s.capitalize()} rib {i}','Bones','sup') for i in range(2,13) for s in ('right','left')]+[
('cvertebra_C7','C7 vertebra','Bones','sup')]+[(f'thvertebra_T{i}',f'T{i} vertebra','Bones','sup') for i in range(1,13)]+[
('scapula_right','Right scapula','Bones','sup'),('scapula_left','Left scapula','Bones','sup'),
('humerus_thorax_right','Right humerus (head)','Bones','sup'),('humerus_thorax_left','Left humerus (head)','Bones','sup'),('costal_cartilages','Costal cartilages','Bones','exp'),
('anterior_scalene_right','Right anterior scalene','Muscles','core'),('anterior_scalene_left','Left anterior scalene','Muscles','core'),
('middle_scalene_right','Right middle scalene','Muscles','core'),('middle_scalene_left','Left middle scalene','Muscles','core'),
('sternocleidomastoid_right','Right sternocleidomastoid','Muscles','core'),('sternocleidomastoid_left','Left sternocleidomastoid','Muscles','core'),
('posterior_scalene_right','Right posterior scalene','Muscles','exp'),('posterior_scalene_left','Left posterior scalene','Muscles','exp'),
('levator_scapulae_right','Right levator scapulae','Muscles','exp'),('levator_scapulae_left','Left levator scapulae','Muscles','exp'),
('prevertebral_right','Right prevertebral muscles (longus colli)','Muscles','exp'),('prevertebral_left','Left prevertebral muscles (longus colli)','Muscles','exp'),
('autochthon_right','Right deep back muscles (erector spinae)','Muscles','exp'),('autochthon_left','Left deep back muscles (erector spinae)','Muscles','exp'),
]
K={k:i for i,(k,*_) in enumerate(D,1)}; s=np.zeros(ct.shape,np.uint8)
def put(key,m,over=False):
    m=m if over else m&(s==0); s[m]=K[key]
# TotalSegmentator `total`
same=['lung_upper_lobe_right','lung_middle_lobe_right','lung_lower_lobe_right','lung_upper_lobe_left','lung_lower_lobe_left','thyroid_gland','liver','stomach','spleen',
 'brachiocephalic_vein_right','brachiocephalic_vein_left','brachiocephalic_trunk','common_carotid_artery_right','common_carotid_artery_left','subclavian_artery_right','subclavian_artery_left',
 'pulmonary_vein','atrial_appendage_left','spinal_cord','sternum','clavicula_right','clavicula_left','scapula_right','scapula_left','costal_cartilages','autochthon_right','autochthon_left']+[f'rib_{sd}_{i}' for i in range(1,13) for sd in ('right','left')]
for k in same: put(k,t==T[k])
put('heart_thorax',(t==T['heart'])&(V!=1)); put('esophagus_thorax',t==T['esophagus']); put('superior_vena_cava_thorax',t==T['superior_vena_cava']); put('vena_cava_inferior_thorax',t==T['inferior_vena_cava'])
put('cvertebra_C7',t==T['vertebrae_C7'])
for i in range(1,13): put(f'thvertebra_T{i}',t==T[f'vertebrae_T{i}'])
put('humerus_thorax_right',t==T['humerus_right']); put('humerus_thorax_left',t==T['humerus_left'])
# derived vessels
s[V==1]=K['pulmonary_artery']; s[V==2]=K['ascending_aorta']; s[V==3]=K['aortic_arch']; s[V==4]=K['descending_aorta']
# heart: TotalSegmentator leaves the aortic root and outflow tracts between the chambers unlabelled; close the gaps (soft tissue only)
h=s==K['heart_thorax']; hc=ndi.binary_closing(np.pad(h,8),iterations=6)[8:-8,8:-8,8:-8]; s[hc&(s==0)&(ct>0)]=K['heart_thorax']
# airway: trachea above the carina, bronchi below, sides split at the carina
aw=air|(t==T['trachea']); aw&=np.isin(s,[0])|aw&(t==T['trachea'])
zz=np.arange(ct.shape[2])[None,None,:]; xx=np.arange(ct.shape[0])[:,None,None]
cx=np.where(aw[:,:,CAR+2])[0].mean(); print('carina x',cx)
s[aw&(zz>CAR)]=K['trachea_thorax']; s[aw&(zz<=CAR)&(xx<cx)]=K['main_bronchus_right']; s[aw&(zz<=CAR)&(xx>=cx)]=K['main_bronchus_left']
# neck tasks, only where nothing is outlined yet
for k in ('internal_jugular_vein_right','internal_jugular_vein_left','cricoid_cartilage','thyroid_cartilage','larynx_air'): put(k,B==BI[k])
for k in ('anterior_scalene_right','anterior_scalene_left','middle_scalene_right','middle_scalene_left','posterior_scalene_right','posterior_scalene_left','sternocleidomastoid_right','sternocleidomastoid_left','levator_scapulae_right','levator_scapulae_left','prevertebral_right','prevertebral_left'): put(k,M==MI[k])
# tidy: body mask, specks
body=ct>-350; body=ndi.binary_opening(body,np.ones((3,3,1),bool)); lab,k=ndi.label(body); sz=np.bincount(lab.ravel()); sz[0]=0; body=lab==sz.argmax()
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
np.save(f'{W}/seg/body.npy',np.packbits(body)); s[~body]=0
airkeys=[K[k] for k in ('trachea_thorax','main_bronchus_right','main_bronchus_left','larynx_air')]+[K[k] for k in D[0][:0]]+list(range(1,6))+[K['stomach'],K['esophagus_thorax']]
s[(ct<-800)&~np.isin(s,airkeys)]=0
for key,i in K.items():
    m=s==i
    if not m.any(): continue
    lab,k=ndi.label(m)
    if k>1:
        sz=np.bincount(lab.ravel()); sz[0]=0; frac=0.15 if key in('pulmonary_artery','main_bronchus_right','main_bronchus_left','pulmonary_vein') else 0.05
        if key in('pulmonary_artery','main_bronchus_right','main_bronchus_left'): frac=0.03
        s[np.isin(lab,[j for j in range(1,k+1) if sz[j]<max(8,frac*sz.max())])]=0
cnt=np.bincount(s.ravel(),minlength=len(D)+1)
for k,i in K.items(): print(f'{i:3d} {k:32s} {cnt[i]/1000:8.1f} ml')
nib.save(nib.Nifti1Image(s,im.affine),f'{W}/seg/w_final.nii.gz'); json.dump(D,open(f'{W}/seg/D.json','w'))
