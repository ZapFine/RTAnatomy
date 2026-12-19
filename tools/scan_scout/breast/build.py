"""Label map for `breast` on the 1 mm working grid: TotalSegmentator (total, breasts, abdominal_muscles, two neck tasks) plus the drafts from pecmin.py and vessels.py."""
import numpy as np, nibabel as nib, json
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
W='/root/w'; ZCUT=46
Lw=lambda n: np.asarray(nib.load(f'{W}/seg/w_{n}.nii.gz').dataobj)
im=nib.load(f'{W}/nii/work.nii.gz'); ct=np.asarray(im.dataobj)
t=Lw('total'); T={v:k for k,v in class_map['total'].items()}
A=Lw('abdominal_muscles'); AI={v:k for k,v in class_map['abdominal_muscles'].items()}
B=Lw('headneck_bones_vessels'); BI={v:k for k,v in class_map['headneck_bones_vessels'].items()}
M=Lw('headneck_muscles'); MI={v:k for k,v in class_map['headneck_muscles'].items()}
P=Lw('pecmin'); V=Lw('vessels'); br=Lw('breasts')>0
S=('right','left')
D=[]
for s in S: D.append((f'breast_{s}',f'{s.capitalize()} breast','Organs','core'))
for s in S: D.append((f'lung_breast_{s}',f'{s.capitalize()} lung','Organs','core'))
D+=[('heart_thorax','Heart','Organs','core'),('esophagus_thorax','Oesophagus','Organs','core'),('thyroid_gland','Thyroid','Organs','core'),('trachea_thorax','Trachea','Organs','sup'),
 ('cricoid_cartilage','Cricoid cartilage','Organs','core'),('liver','Liver (upper part)','Organs','sup'),('stomach','Stomach','Organs','exp'),('spleen','Spleen','Organs','exp'),
 ('spinal_cord','Spinal cord','Nervous system','core')]
for s in S: D.append((f'internal_mammary_vessels_{s}',f'{s.capitalize()} internal mammary vessels (draft)','Vessels','core'))
for s in S: D.append((f'subclavian_artery_{s}',f'{s.capitalize()} subclavian artery','Vessels','core'))
for s in S: D.append((f'brachiocephalic_vein_{s}',f'{s.capitalize()} brachiocephalic vein','Vessels','core'))
for s in S: D.append((f'internal_jugular_vein_{s}',f'{s.capitalize()} internal jugular vein','Vessels','core'))
for s in S: D.append((f'common_carotid_artery_{s}',f'{s.capitalize()} common carotid artery','Vessels','core'))
D+=[('brachiocephalic_trunk','Brachiocephalic trunk','Vessels','sup'),('aorta','Thoracic aorta','Vessels','sup'),('pulmonary_artery','Pulmonary trunk and arteries (draft)','Vessels','sup'),('superior_vena_cava_thorax','Superior vena cava','Vessels','sup'),
 ('pulmonary_vein','Pulmonary veins (central parts)','Vessels','exp'),('vena_cava_inferior_thorax','Inferior vena cava','Vessels','exp'),('atrial_appendage_left','Left atrial appendage','Organs','exp')]
for k,nm,tier in (('pectoralis_major','pectoralis major (draft)','core'),('pectoralis_minor','pectoralis minor (draft)','core'),('serratus_anterior','serratus anterior','core'),('latissimus_dorsi','latissimus dorsi','core'),
                  ('sternocleidomastoid','sternocleidomastoid','core'),('anterior_scalene','anterior scalene','core'),('middle_scalene','middle scalene','sup'),('posterior_scalene','posterior scalene','exp'),
                  ('trapezius','trapezius','sup'),('levator_scapulae','levator scapulae','exp'),('prevertebral','prevertebral muscles (longus colli)','exp'),('autochthon','deep back muscles (erector spinae)','exp')):
    for s in S: D.append((f'{k}_{s}',f'{s.capitalize()} {nm}','Muscles',tier))
D+=[('sternum','Sternum','Bones','core')]
for s in S: D.append((f'clavicula_{s}',f'{s.capitalize()} clavicle','Bones','core'))
for s in S: D.append((f'humerus_thorax_{s}',f'{s.capitalize()} humerus (head)','Bones','core'))
for s in S: D.append((f'rib_{s}_1',f'{s.capitalize()} first rib','Bones','core'))
D+=[(f'rib_{s}_{i}',f'{s.capitalize()} rib {i}','Bones','sup') for i in range(2,13) for s in S]
D+=[('costal_cartilages','Costal cartilages','Bones','sup')]
for s in S: D.append((f'scapula_{s}',f'{s.capitalize()} scapula','Bones','sup'))
D+=[(f'cvertebra_C{i}',f'C{i} vertebra','Bones','exp' if i<7 else 'sup') for i in (5,6,7)]+[(f'thvertebra_T{i}',f'T{i} vertebra','Bones','sup') for i in range(1,13)]
K={k:i for i,(k,*_) in enumerate(D,1)}; assert len(D)<250
s=np.zeros(ct.shape,np.uint8)
def put(key,m,over=False):
    m=m if over else m&(s==0); s[m]=K[key]
tt=lambda *n: np.isin(t,[T[x] for x in n])
# bones and organs from `total`
for sd in S:
    for k in (f'clavicula_{sd}',f'scapula_{sd}',f'subclavian_artery_{sd}',f'brachiocephalic_vein_{sd}',f'common_carotid_artery_{sd}',f'autochthon_{sd}'): put(k,tt(k))
    for i in range(1,13): put(f'rib_{sd}_{i}',tt(f'rib_{sd}_{i}'))
    put(f'humerus_thorax_{sd}',tt(f'humerus_{sd}'))
    put(f'lung_breast_{sd}',tt(*[n for n in T if n.startswith('lung_') and n.endswith(sd)]))
for k in ('sternum','costal_cartilages','thyroid_gland','liver','stomach','spleen','spinal_cord','brachiocephalic_trunk','aorta','pulmonary_vein','atrial_appendage_left'): put(k,tt(k))
zz=np.arange(ct.shape[2])[None,None,:]; PAZ=165   # the TotalSegmentator heart label narrows to a waist here: above it is only the pulmonary trunk and arteries
put('pulmonary_artery',tt('heart')&(zz>PAZ)); put('heart_thorax',tt('heart')&(zz<=PAZ)); put('esophagus_thorax',tt('esophagus')); put('trachea_thorax',tt('trachea')); put('superior_vena_cava_thorax',tt('superior_vena_cava')); put('vena_cava_inferior_thorax',tt('inferior_vena_cava'))
for i in (5,6,7): put(f'cvertebra_C{i}',tt(f'vertebrae_C{i}'))
for i in range(1,13): put(f'thvertebra_T{i}',tt(f'vertebrae_T{i}'))
# heart: close the unlabelled gaps between chambers and great vessel roots (soft tissue only)
h=s==K['heart_thorax']; hc=ndi.binary_closing(np.pad(h,8),iterations=6)[8:-8,8:-8,8:-8]; s[hc&(s==0)&(ct>0)&(zz<=PAZ)]=K['heart_thorax']
# neck tasks
for sd in S:
    put(f'internal_jugular_vein_{sd}',B==BI[f'internal_jugular_vein_{sd}'])
    for k in ('sternocleidomastoid','anterior_scalene','middle_scalene','posterior_scalene','levator_scapulae','prevertebral'): put(f'{k}_{sd}',M==MI[f'{k}_{sd}'])
put('cricoid_cartilage',B==BI['cricoid_cartilage'])
# muscles: abdominal_muscles task, pectoral drafts
s6=ndi.generate_binary_structure(3,1)
for i,sd in enumerate(S):
    mn=ndi.binary_closing(P==i+1,s6)|(P==i+1); put(f'pectoralis_minor_{sd}',mn)
    mj=(A==AI[f'pectoralis_major_{sd}'])|(P==i+3); mj=ndi.binary_closing(mj,s6,iterations=2)|mj
    for z in range(mj.shape[2]):
        if mj[:,:,z].any(): mj[:,:,z]=ndi.binary_fill_holes(mj[:,:,z])
    put(f'pectoralis_major_{sd}',mj&(ct>-40))
    for k in ('serratus_anterior','latissimus_dorsi'): put(f'{k}_{sd}',A==AI[f'{k}_{sd}'])
    put(f'trapezius_{sd}',(A==AI[f'trapezius_{sd}'])|(M==MI[f'trapezius_{sd}']))
# internal mammary vessels: thicken by one voxel in the slice so they can be seen and tapped
for i,sd in enumerate(S): put(f'internal_mammary_vessels_{sd}',ndi.binary_dilation(V==i+1,np.ones((3,3,1),bool))&(ct>-60))
# breasts: split at the middle of the sternum, stop at the lower edge of the sternoclavicular joints, never over another outline
stx=np.where((s==K['sternum']).any((1,2)))[0]; cx=(stx.min()+stx.max())//2
cl=(s==K['clavicula_right'])|(s==K['clavicula_left']); med=cl[cx-28:cx+28]; zsc=np.where(med.any((0,1)))[0].min(); print('midline x',cx,'lower edge of sternoclavicular joints z',zsc)
xx=np.arange(ct.shape[0])[:,None,None]; zz=np.arange(ct.shape[2])[None,None,:]
brm=br&(zz<=zsc)
put('breast_right',brm&(xx<cx)); put('breast_left',brm&(xx>=cx))
# tidy: body mask, no outline on air (except airways, lungs, stomach, oesophagus), specks
body=ct>-350; body=ndi.binary_opening(body,np.ones((3,3,1),bool)); lab,k=ndi.label(body); sz=np.bincount(lab.ravel()); sz[0]=0; body=lab==sz.argmax()
for z in range(body.shape[2]): body[:,:,z]=ndi.binary_fill_holes(body[:,:,z])
np.save(f'{W}/seg/body.npy',np.packbits(body)); s[~body]=0
airok=[K[k] for k in ('trachea_thorax','lung_breast_right','lung_breast_left','stomach','esophagus_thorax')]
s[(ct<-700)&~np.isin(s,airok)]=0
s[:,:,:ZCUT]=0
for key,i in K.items():
    m=s==i
    if not m.any(): continue
    lab,k=ndi.label(m)
    if k>1:
        sz=np.bincount(lab.ravel()); sz[0]=0; frac=0.02 if key.startswith(('internal_mammary','breast','pectoralis','costal')) else 0.05
        s[np.isin(lab,[j for j in range(1,k+1) if sz[j]<max(8,frac*sz.max())])]=0
cnt=np.bincount(s.ravel(),minlength=len(D)+1)
for k,i in K.items(): print(f'{i:3d} {k:34s} {cnt[i]/1000:8.1f} ml')
nib.save(nib.Nifti1Image(s,im.affine),f'{W}/seg/w_final.nii.gz'); json.dump(D,open(f'{W}/seg/D.json','w'))
