import nibabel as nib,numpy as np
from PIL import Image,ImageDraw
V={}
def V_(k):
    if k not in V:
        v=nib.load(f'g/{k}.nii.gz').get_fdata().astype('f4'); V[k]=(np.clip(v/np.percentile(v[v>0],99.3),0,1)**.8*255).astype('uint8')
    return V[k]
def sl(k,view,s):
    v=V_(k); a=v[:,:,s].T if view=='ax' else v[:,s,:].T if view=='cor' else v[s,:,:].T
    return a[::-1,::-1]
def sheet(items,out,cols=4,S=460,box=None):
    ts=[]
    for k,view,s in items:
        a=sl(k,view,s)
        if box: H,W=a.shape;a=a[int(box[1]*H):int(box[3]*H),int(box[0]*W):int(box[2]*W)]
        i=Image.fromarray(a).resize((S,int(S*a.shape[0]/a.shape[1])),Image.BICUBIC); ImageDraw.Draw(i).text((3,3),f'{k} {view}{s}',fill=255); ts.append(i)
    h=max(t.size[1] for t in ts); O=Image.new('L',(cols*S,-(-len(ts)//cols)*h))
    for j,t in enumerate(ts): O.paste(t,((j%cols)*S,(j//cols)*h))
    O.save(out,quality=88)
