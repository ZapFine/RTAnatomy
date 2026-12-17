import numpy as np, nibabel as nib, json, os
from scipy import ndimage as ndi
from totalsegmentator.map_to_binary import class_map
ct=np.asarray(nib.load('nii/hn_ct.nii.gz').dataobj); aff=nib.load('nii/hn_ct.nii.gz').affine
def load(t):
    s=np.asarray(nib.load(f'seg/{t}.nii.gz').dataobj).astype(np.uint8); inv={v:k for k,v in class_map[t].items()}; return s,inv
out=np.zeros(ct.shape,np.uint8); K={}  # key->id
def put(mask,key):
    if key not in K: K[key]=len(K)+1
    out[mask]=K[key]
def lcc(m,keep=1,minfrac=0.15):
    lab,k=ndi.label(m)
    if k<=1: return m
    sz=ndi.sum(m,lab,range(1,k+1)); order=np.argsort(-sz); ok=[o+1 for i,o in enumerate(order) if i<keep and sz[o]>=minfrac*sz[order[0]]]
    return np.isin(lab,ok)
T,ti=load('total'); B,bi=load('headneck_bones_vessels'); M,mi=load('headneck_muscles'); G,gi=load('head_glands_cavities'); H,hi=load('head_muscles')
have_cf=os.path.exists('seg/craniofacial_structures.nii.gz')
if have_cf: Cf,ci=load('craniofacial_structures')
# order = display order in the list; later puts override earlier ones
for k in ['brain','skull']: put(T==ti[k], {'skull':'skull_hn','brain':'brain'}[k])
for v in ['C1','C2','C3','C4','C5','C6','C7','T1','T2','T3','T4']: put(lcc(T==ti['vertebrae_'+v]),'vertebrae_'+v)
for k in ['clavicula_right','clavicula_left','rib_right_1','rib_left_1','rib_right_2','rib_left_2','scapula_right','scapula_left','sternum']: put(lcc(T==ti[k]),k)
put(T==ti['spinal_cord'],'spinal_cord')
put((T==ti['lung_upper_lobe_right'])|(T==ti['lung_lower_lobe_right']),'lung_apex_right'); put((T==ti['lung_upper_lobe_left'])|(T==ti['lung_lower_lobe_left']),'lung_apex_left')
for k in ['trachea','esophagus','thyroid_gland']: put(lcc(T==ti[k]),k)
for k in ['autochthon_right','autochthon_left']: put(T==ti[k],k)
for k in ['brachiocephalic_trunk','subclavian_artery_right','subclavian_artery_left','brachiocephalic_vein_right','brachiocephalic_vein_left','common_carotid_artery_right','common_carotid_artery_left']: put(lcc(T==ti[k]),k)
for k in ['trapezius','levator_scapulae','sternocleidomastoid','anterior_scalene','middle_scalene','posterior_scalene','prevertebral','platysma']:
    for s in ['right','left']: put(lcc(M==mi[f'{k}_{s}'],2),f'{k}_{s}')
for a,b in [('sterno_thyroid','sternothyroid'),('thyrohyoid','thyrohyoid')]:
    for s in ['right','left']: put(lcc(M==mi[f'{a}_{s}']),f'{b}_{s}')
put((M==mi['superior_pharyngeal_constrictor'])|(M==mi['middle_pharyngeal_constrictor'])|(M==mi['inferior_pharyngeal_constrictor']),'pharyngeal_constrictors')
for k in ['temporalis','masseter','lateral_pterygoid','medial_pterygoid','digastric']:
    for s in ['right','left']: put(lcc(H==hi[f'{k}_{s}']),f'{k}_{s}')
put(lcc(H==hi['tongue']),'tongue')
for k in ['soft_palate','nasopharynx','oropharynx','hypopharynx','nasal_cavity_right','nasal_cavity_left','auditory_canal_right','auditory_canal_left','parotid_gland_right','parotid_gland_left','submandibular_gland_right','submandibular_gland_left','optic_nerve_right','optic_nerve_left']:
    put(G==gi[k],k)
for k in ['larynx_air','thyroid_cartilage','cricoid_cartilage','hyoid']: put(lcc(B==bi[k]),k)
for s in ['right','left']:
    put(lcc(B==bi[f'styloid_process_{s}']),f'styloid_{s}'); put(lcc(B==bi[f'internal_carotid_artery_{s}'],2),f'internal_carotid_artery_{s}'); put(lcc(B==bi[f'internal_jugular_vein_{s}'],2),f'internal_jugular_vein_{s}')
mand=np.asarray(nib.load('seg/mandible.nii.gz').dataobj)>0; put(mand&(out==K['skull_hn']),'mandible')
put(np.asarray(nib.load('seg/cyst.nii.gz').dataobj)>0,'cyst_hn')
out[ct<=-1000]=np.where(np.isin(out[ct<=-1000],[K[k] for k in ['larynx_air','nasopharynx','oropharynx','hypopharynx','nasal_cavity_right','nasal_cavity_left','auditory_canal_right','auditory_canal_left','trachea','lung_apex_right','lung_apex_left']]),out[ct<=-1000],0) if False else out[ct<=-1000]
nib.save(nib.Nifti1Image(out,aff),'seg/hn_merged.nii.gz'); json.dump(K,open('seg/k2id_raw.json','w'))
c=np.bincount(out.ravel(),minlength=len(K)+1); print({k:int(c[i]) for k,i in K.items()})
