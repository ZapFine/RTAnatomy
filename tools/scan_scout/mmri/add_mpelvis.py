import sys; sys.path.insert(0,'/root/w/pro')
from ovc import *; from polyseg import *
C=vol.case('mpelvis'); S0=C['sg'].transpose(2,1,0).copy(); S0[S0>67]=0; hu=C['lut'][C['ct']].transpose(2,1,0).astype('f4'); sm=ndi.gaussian_filter(hu[:,:,:140],(1,1,1)); sh=S0.shape
K={36:[(146,195),(152,188),(160,190),(158,200),(150,215),(144,228),(138,230),(142,212)],44:[(158,181),(164,181),(158,195),(150,210),(146,222),(140,228),(137,215),(139,200),(146,190)],
50:[(162,160),(168,166),(166,183),(158,198),(150,212),(143,226),(137,222),(137,205),(139,188),(146,176),(152,166)],56:[(152,150),(166,153),(166,168),(163,186),(157,200),(150,215),(143,228),(136,224),(136,205),(138,185),(140,170),(146,158)],
62:[(146,148),(158,152),(160,165),(160,183),(158,197),(150,212),(145,226),(138,224),(136,205),(138,185),(139,168),(143,158)],68:[(142,150),(154,152),(155,170),(154,193),(147,212),(143,225),(137,222),(134,205),(135,185),(139,165)],
76:[(137,172),(143,176),(144,195),(142,215),(137,224),(132,212),(131,195),(133,182)],84:[(133,165),(139,165),(139,190),(137,214),(132,216),(130,195),(131,178)],92:[(130,168),(136,168),(137,190),(134,208),(129,205),(128,185)]}
Mi={z:[(371-x,y) for x,y in p] for z,p in K.items()}
S=S0.copy(); new=[]
for i,(k,n,p) in enumerate([('obturator_internus_right','Right obturator internus (draft)',K),('obturator_internus_left','Left obturator internus (draft)',Mi)]):
    m=ndi.binary_dilation(fill(p,sh,34,97),iterations=1); m[:,:,:140]&=(sm>15)&(sm<125); m=ndi.binary_opening(m,iterations=1); m=biggest(ndi.gaussian_filter(m.astype('f4'),1)>.5)&(S0==0); m=biggest(m)
    S[m]=68+i; new.append((68+i,k,n,'Muscles','core')); print(k,m.sum()/1000)
np.save('g/mpelvis_seg.npy',S); import json; json.dump(new,open('g/mpelvis_new.json','w'))
ovc('mpelvis',S.transpose(2,1,0),[('ax',z) for z in (36,44,50,56,62,68,76,84,92)]+[('cor',90),('cor',70),('cor',110)],'v/c5.jpg',cols=4,S=480,box=(.2,.3,.8,.98),grid=False)
