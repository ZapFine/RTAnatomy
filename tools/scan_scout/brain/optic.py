"""Optic nerves, chiasm and the start of the tracts by a least-cost path through nerve-like signal on the 3D T1 + contrast.
Hand-placed waypoints (grid voxels) from viewing the slices; the path between them follows tissue of nerve brightness."""
import nibabel as nib,numpy as np,json,sys
from scipy import ndimage as ndi
from skimage.graph import route_through_array
G='/root/w/g2/'; SP=0.8
a=np.asarray(nib.load(G+'t1c.nii.gz').dataobj).astype(np.float32); sm=ndi.gaussian_filter(a,0.6)
h=np.asarray(nib.load(G+'hyp.nii.gz').dataobj)
E=np.load(G+'eyes.npy',allow_pickle=True).item()
gm=float(np.median(a[np.asarray(nib.load(G+'aparc.nii.gz').dataobj)>1000]))
print('grey matter',gm)
W=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
canal={'left':W.get('cl',[103,172,100]),'right':W.get('cr',[137,172,100])}
chi=W.get('ch',[118,156,102])
cost=1+np.clip(((sm-gm*1.05)/(0.18*gm))**2,0,60)
def path(p,q,pad=12):
    lo=np.maximum(np.minimum(p,q)-pad,0); hi=np.minimum(np.maximum(p,q)+pad+1,a.shape)
    sub=cost[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]
    idx,c=route_through_array(sub,tuple(np.array(p)-lo),tuple(np.array(q)-lo),fully_connected=True,geometric=True)
    return np.array(idx)+lo
out={}
for side in ('left','right'):
    c,pts=E[side]; cn=np.array(canal[side])
    d=((pts-cn)**2).sum(1); pole=pts[np.argmin(d)]           # back of the globe nearest the canal
    p1=path(pole,cn); p2=path(cn,np.array(chi)+[(-4 if side=='left' else 4),0,0])
    tract=np.argwhere(h==(965 if side=='left' else 964))
    tstart=tract[np.argmax(tract[:,1])]                       # most anterior voxel of the HypVINN tract
    p3=path(np.array(chi)+[(-4 if side=='left' else 4),0,0],tstart)
    out[side]=dict(orb=p1.tolist(),cis=p2.tolist(),tr=p3.tolist(),pole=pole.tolist())
    print(side,'pole',pole,'canal',cn,'tract start',tstart,'lens',len(p1),len(p2),len(p3))
json.dump(out,open(G+'optic_paths.json','w'))
