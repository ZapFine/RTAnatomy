"""Blank the face: everything in front of the eyes, and in front of the back of the maxillary sinuses below the orbits. Eyes, forehead and ears are kept."""
import nibabel as nib,numpy as np,json
G='/root/w/g2/'
L=np.asarray(nib.load(G+'labels.nii.gz').dataobj); lab={l['key']:l['id'] for l in json.load(open(G+'labels.json'))}
eye=np.isin(L,[lab['eye_left'],lab['eye_right'],lab['lens_left'],lab['lens_right']]); p=np.argwhere(eye)
yfront=p[:,1].max(); ztop=p[:,2].max(); zbot=p[:,2].min()
print('eye front y',yfront,'eye z',zbot,ztop)
keep=np.ones(L.shape,bool)
keep[:,yfront+4:,:ztop+12]=False          # nose, eyelids, cheeks in front of the eyes, up to 1 cm above the eyes
keep[:,182:,:zbot-2]=False                 # below the orbits: maxillary sinuses, nose, mouth, jaw
np.save(G+'keep.npy',keep)
