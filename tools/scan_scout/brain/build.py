"""Build the brain label map on the 0.8 mm grid from FastSurfer (DKT + aseg), HypVINN, the eye trace and the optic path."""
import nibabel as nib,numpy as np,json
from scipy import ndimage as ndi
G='/root/w/g2/'; SP=0.8
g=nib.load(G+'t1c.nii.gz'); a=np.asarray(g.dataobj).astype(np.float32)
A=np.asarray(nib.load(G+'aparc.nii.gz').dataobj).astype(int); H=np.asarray(nib.load(G+'hyp.nii.gz').dataobj).astype(int)
E=np.load(G+'eyes.npy',allow_pickle=True).item(); P=json.load(open(G+'optic_paths.json'))
LOBE={'frontal':[3,12,14,18,19,20,27,28,32],'precentral':[24,17],'parietal':[8,22,25,29,31],'temporal':[6,7,9,15,16,30,33,34],
      'occipital':[5,11,13,21],'insula':[35],'cingulate':[2,10,23,26]}
# label list: key, name, cat, tier
LAB=[]; vol=np.zeros(a.shape,np.uint8)
def add(key,name,cat,tier,mask,over=False):
    i=len(LAB)+1; m=mask&((vol==0)|over); vol[m]=i; LAB.append(dict(id=i,key=key,name=name,cat=cat,tier=tier)); return i
S=[('right','Right'),('left','Left')]
ball=lambda r: (lambda z: (z[0]**2+z[1]**2+z[2]**2)<=r*r)(np.ogrid[-4:5,-4:5,-4:5])
# ---- optic apparatus (drawn first so nothing paints over it)
chi=np.array([118,156,102]); zz,yy,xx=np.indices(a.shape,sparse=True)
dchi=np.sqrt(((zz-chi[0])**2+(yy-chi[1])**2+((xx-chi[2])*1.6)**2))*SP      # flatter top to bottom
chiasm=np.zeros(a.shape,bool); nerves={}; tracts={}
for side,_ in S:
    v=P[side]; m_n=np.zeros(a.shape,bool); m_t=np.zeros(a.shape,bool)
    for part,r in (('orb',2.0),('cis',1.8),('tr',1.8)):
        m=np.zeros(a.shape,bool); m[tuple(np.array(v[part]).T)]=True; m=ndi.binary_dilation(m,ball(r))
        if part=='tr': m_t|=m
        else: m_n|=m
    nerves[side]=m_n; tracts[side]=m_t
allopt=nerves['left']|nerves['right']|tracts['left']|tracts['right']
chiasm=allopt&(dchi<6.5)
add('optic_chiasm','Optic chiasm','Nervous system','core',chiasm)
for side,Sd in S:
    add(f'optic_nerve_brain_{side}',f'{Sd} optic nerve','Nervous system','core',nerves[side]&~chiasm)
for side,Sd in S:
    hv=H==(965 if side=='left' else 964)
    add(f'optic_tract_{side}',f'{Sd} optic tract','Nervous system','sup',(tracts[side]|hv)&~chiasm)
# ---- eyes and lenses
for side,Sd in S:
    c,pts=E[side]; glob=np.zeros(a.shape,bool); glob[tuple(pts.T)]=True
    glob=ndi.binary_closing(glob,ball(2)); 
    ymax=pts[:,1].max(); box=np.zeros(a.shape,bool)
    cz,cy,cx=pts.mean(0).round().astype(int)
    box[cz-7:cz+8, ymax-8:ymax+4, cx-7:cx+8]=True
    sm=ndi.gaussian_filter(a,0.7)
    vit=np.median(a[glob]); cand=box&(sm>vit+25)&(sm<120)&ndi.binary_dilation(glob,ball(3))
    lab,k=ndi.label(cand)
    if k:
        sz=ndi.sum(cand,lab,range(1,k+1)); lens=lab==(np.argmax(sz)+1)
    else: lens=np.zeros(a.shape,bool)
    lens=ndi.binary_closing(lens,ball(1)); lens=ndi.binary_fill_holes(lens)
    print(side,'vitreous',vit,'lens ml',lens.sum()*SP**3/1000,'globe ml',glob.sum()*SP**3/1000)
    E[side]=(c,glob,lens)
for side,Sd in S: add(f'lens_{side}',f'{Sd} lens','Organs','core',E[side][2])
for side,Sd in S: add(f'eye_{side}',f'{Sd} eye (globe)','Organs','core',ndi.binary_fill_holes(E[side][1]|E[side][2]))
# ---- pituitary region (HypVINN)
add('pituitary','Pituitary gland','Organs','core',H==974)
add('pituitary_stalk','Pituitary stalk (infundibulum)','Nervous system','sup',H==975)
add('hypothalamus','Hypothalamus','Nervous system','exp',np.isin(H,[977,978,979,980,981,982,983,984,976,122]))
add('mammillary_bodies','Mammillary bodies','Nervous system','exp',np.isin(H,[963,966]))
add('fornix','Fornix','Nervous system','exp',np.isin(H,[971,972]))
add('pineal_gland','Pineal gland','Nervous system','exp',H==973)
# ---- deep structures (FastSurfer aseg)
add('brainstem','Brainstem','Nervous system','core',A==16)
for side,Sd in S:
    r=side=='right'
    add(f'hippocampus_{side}',f'{Sd} hippocampus','Nervous system','core',A==(53 if r else 17))
for side,Sd in S: add(f'amygdala_{side}',f'{Sd} amygdala','Nervous system','sup',A==(54 if r else 18) if (r:=side=='right') or True else None)
for side,Sd in S: r=side=='right'; add(f'thalamus_{side}',f'{Sd} thalamus','Nervous system','sup',A==(49 if r else 10))
for side,Sd in S: r=side=='right'; add(f'caudate_{side}',f'{Sd} caudate nucleus','Nervous system','sup',A==(50 if r else 11))
for side,Sd in S: r=side=='right'; add(f'putamen_{side}',f'{Sd} putamen','Nervous system','exp',A==(51 if r else 12))
for side,Sd in S: r=side=='right'; add(f'globus_pallidus_{side}',f'{Sd} globus pallidus','Nervous system','exp',A==(52 if r else 13))
for side,Sd in S: r=side=='right'; add(f'cerebellum_{side}',f'{Sd} cerebellar hemisphere','Nervous system','core',np.isin(A,[46,47] if r else [7,8]))
for side,Sd in S: r=side=='right'; add(f'lateral_ventricle_{side}',f'{Sd} lateral ventricle','Nervous system','sup',np.isin(A,[43,44,63] if r else [4,5,31]))
add('third_ventricle','Third ventricle','Nervous system','sup',(A==14)|(H==970))
add('fourth_ventricle','Fourth ventricle','Nervous system','sup',A==15)
# ---- corpus callosum: white matter where the two hemispheres' white matter meet, 5 mm either side
wmL=A==2; wmR=A==41
meet=ndi.binary_dilation(wmL,iterations=2)&ndi.binary_dilation(wmR,iterations=2)
cc=(wmL|wmR)&(ndi.distance_transform_edt(~meet)*SP<=5)
lv=np.isin(A,[4,43]); zlv=np.argwhere(lv)[:,2].min()
cc&=(np.indices(a.shape)[2]>=zlv)       # leave out the anterior commissure and lower midline white matter
add('corpus_callosum','Corpus callosum','Nervous system','sup',cc)
LOBES_ON=False
# ---- lobes: cortex of each lobe plus the white matter within 8 mm of it
for side,Sd in (S if LOBES_ON else []):
    base=2000 if side=='right' else 1000; wm=(A==(41 if side=='right' else 2))&(vol==0)
    lobe=np.zeros(a.shape,np.int16); 
    for li,(ln,regs) in enumerate(LOBE.items()): lobe[np.isin(A,[base+r for r in regs])]=li+1
    d,ind=ndi.distance_transform_edt(lobe==0,return_indices=True)
    near=lobe[tuple(ind)]; ext=np.where(wm&(d*SP<=8),near,0); lobe=np.where(lobe>0,lobe,ext)
    names={'frontal':'frontal lobe','precentral':'precentral gyrus (motor cortex)','parietal':'parietal lobe','temporal':'temporal lobe','occipital':'occipital lobe','insula':'insula','cingulate':'cingulate gyrus'}
    tiers={'frontal':'core','precentral':'sup','parietal':'core','temporal':'core','occipital':'core','insula':'sup','cingulate':'exp'}
    for li,ln in enumerate(LOBE):
        key=f'{ln}_lobe_{side}' if ln in ('frontal','parietal','temporal','occipital') else (f'precentral_gyrus_{side}' if ln=='precentral' else f'{ln}_{side}' if ln=='insula' else f'cingulate_gyrus_{side}')
        LAB_name=f'{Sd} {names[ln]}'
        add(key,LAB_name,'Nervous system',tiers[ln],lobe==li+1)
nib.save(nib.Nifti1Image(vol,g.affine),G+'labels.nii.gz')
for l in LAB: l['ml']=round(float((vol==l['id']).sum()*SP**3/1000),2)
json.dump(LAB,open(G+'labels.json','w'),indent=0)
for l in LAB: print(l['id'],l['key'],l['ml'])
