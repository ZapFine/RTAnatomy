"""rmri outlines: polygons on axial key slices, shape-interpolated; levator from coronal lines snapped to dark; TotalSegmentator for bones, vessels, muscles, bladder, bowel."""
import numpy as np,nibabel as nib,json
from scipy import ndimage as ndi
from skimage.draw import polygon as pg
T=nib.load('g_ax.nii.gz'); 
def ld(k): v=np.asarray(nib.load(f'g_{k}.nii.gz').dataobj).astype(np.float32); return v/np.percentile(v[v>0],99)
A,C=ld('ax'),ld('cor'); sh=A.shape; X,Y,Z=np.indices(sh)
ts=np.asarray(nib.load('ts/ax.nii.gz').dataobj); tc=np.asarray(nib.load('ts/cor.nii.gz').dataobj)
sm=ndi.gaussian_filter(A,(.8,.8,.3))
import math
ell=lambda cx,cy,rx,ry:[(cx+rx*math.cos(t*math.pi/10),cy+ry*math.sin(t*math.pi/10)) for t in range(20)]
def spl(p,n=120):
    p=np.array(p,float); q=np.vstack([p[-2:],p,p[:3]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    from scipy.interpolate import CubicSpline,PchipInterpolator
    c=CubicSpline(d,q); return c(np.linspace(d[2],d[len(p)+2],n))
def vol(P,lo=None,hi=None):
    zs=sorted(P); sd={}
    for z in zs:
        m=np.zeros(sh[:2],bool); p=spl(P[z]); r,c=pg(p[:,0],p[:,1],sh[:2]); m[r,c]=1; sd[z]=ndi.distance_transform_edt(~m)-ndi.distance_transform_edt(m)
    o=np.zeros(sh,bool)
    for a,b in zip(zs[:-1],zs[1:]):
        for z in range(a,b+1): t=(z-a)/(b-a); o[:,:,z]=((1-t)*sd[a]+t*sd[b])<0
    lo=zs[0] if lo is None else lo; hi=zs[-1] if hi is None else hi
    for z in range(lo,zs[0]): o[:,:,z]=sd[zs[0]]<0
    for z in range(zs[-1]+1,hi+1): o[:,:,z]=sd[zs[-1]]<0
    return o
RECT={35:ell(123,86,12,19),45:[(122,112),(131,109),(135,100),(137,85),(132,74),(124,69),(115,73),(109,85),(108,97),(112,108)],
 56:[(122,115),(131,115),(136,110),(137,98),(135,85),(129,72),(122,69),(114,75),(109,88),(109,102),(113,111)],
 66:[(126,119),(138,118),(139,105),(138,90),(133,78),(124,71),(115,76),(109,90),(106,104),(112,114)],
 77:[(124,121),(137,120),(145,112),(144,98),(141,84),(131,75),(120,75),(109,83),(105,98),(107,110),(113,118)],
 88:[(124,126),(136,124),(146,118),(149,103),(149,86),(142,75),(130,70),(117,71),(108,80),(104,98),(106,112),(113,122)],
 98:[(126,132),(138,130),(148,120),(151,103),(150,88),(141,74),(128,69),(115,71),(107,84),(101,102),(103,118),(113,129)],
 109:[(128,136),(140,132),(148,120),(148,100),(144,82),(135,71),(124,70),(112,75),(104,87),(101,104),(106,120),(116,131)],
 120:[(122,137),(138,135),(146,122),(146,104),(142,85),(130,73),(118,76),(106,84),(102,102),(101,118),(109,132)],
 130:[(120,141),(134,135),(142,122),(143,102),(139,85),(128,77),(118,80),(108,92),(101,105),(95,118),(100,130),(109,137)],
 141:[(120,145),(130,140),(138,130),(141,118),(138,98),(128,87),(118,87),(106,98),(96,107),(94,114),(102,130),(111,142)],
 152:[(122,152),(113,150),(104,143),(97,128),(94,115),(98,104),(112,97),(126,98),(132,108),(134,120),(127,130),(125,142)],
 160:[(130,156),(115,156),(103,148),(97,135),(95,118),(102,108),(114,106),(124,111),(128,124),(131,138)]}
ANAL={3:[(122,93),(133,89),(140,78),(139,66),(134,55),(125,46),(121,46),(113,54),(107,66),(106,78),(111,90)],
 13:[(122,98),(134,94),(140,85),(142,72),(138,60),(130,48),(123,43),(117,47),(109,60),(105,72),(104,82),(110,92)],
 24:[(122,106),(134,103),(141,95),(142,82),(139,70),(131,61),(122,57),(113,61),(106,70),(104,84),(106,95),(112,103)],
 35:[(123,104),(133,103),(140,95),(139,80),(133,68),(123,62),(113,66),(107,80),(105,95),(113,103)],
 40:[(123,108),(132,106),(138,96),(138,82),(132,70),(123,65),(114,69),(108,82),(107,96),(113,106)]}
INN={3:ell(123,73,10,12),13:ell(122.5,75,9.5,11.5),24:ell(122.5,82,11,14),35:ell(123,86,12,19),40:ell(122.5,88,12.5,20)}
MESO={70:[(123,66),(136,79),(143,98),(142,113),(123,119),(105,113),(104,98),(111,77)],
 77:[(123,63),(139,79),(147,101),(145,117),(123,122),(101,118),(100,102),(107,81)],
 88:[(123,134),(142,134),(156,127),(161,114),(156,100),(150,86),(145,78),(135,69),(123,64),(111,68),(101,78),(97,92),(88,104),(82,116),(88,128),(103,135)],
 98:[(120,141),(105,139),(90,133),(81,123),(76,111),(76,101),(83,91),(95,79),(107,68),(121,61),(135,66),(147,77),(156,90),(163,104),(165,117),(161,128),(151,135),(137,140)],
 109:[(125,147),(108,145),(94,139),(83,128),(78,115),(76,100),(78,86),(85,72),(97,60),(110,51),(123,45),(138,51),(151,63),(163,79),(170,95),(171,110),(166,125),(156,136),(141,144)],
 120:[(123,146),(105,145),(92,139),(81,126),(75,110),(74,95),(78,81),(86,67),(99,53),(113,44),(125,42),(140,45),(155,55),(166,70),(172,85),(173,100),(170,113),(164,125),(152,136),(138,144)],
 130:[(122,150),(105,148),(92,141),(82,128),(77,112),(76,95),(80,78),(87,63),(97,51),(110,45),(125,45),(140,45),(153,50),(163,62),(170,78),(172,95),(170,112),(163,128),(152,140),(138,148)],
 141:[(122,153),(105,152),(92,145),(82,132),(76,115),(77,98),(83,82),(90,68),(96,55),(106,48),(122,48),(138,50),(147,56),(153,70),(159,84),(164,100),(167,118),(162,134),(150,147),(136,152)],
 152:[(122,152),(105,149),(92,138),(85,122),(84,105),(88,88),(94,71),(100,56),(113,51),(130,52),(143,53),(149,64),(155,80),(160,96),(161,112),(156,128),(146,139),(135,146)],
 163:[(120,140),(100,138),(90,124),(88,106),(92,86),(98,68),(106,58),(122,57),(138,57),(146,68),(151,84),(151,104),(146,120),(135,132)]}
PRO={45:ell(122,133,12,10),50:ell(122.5,136,16,13),56:ell(123,137,19,18),66:ell(123,139,26,17),77:ell(123,139,28,14),88:ell(123,144,23,7.5),91:ell(123,146,18,5)}
SVE={94:[(150,145),(135,149),(123,150),(110,149),(97,145),(95,139),(110,141),(123,141),(137,141),(150,139)],
 98:[(160,146),(145,148),(123,150),(100,149),(85,146),(85,138),(100,142),(123,143),(145,142),(158,137)],
 109:[(165,137),(155,149),(140,153),(123,151),(105,153),(90,147),(80,135),(85,131),(95,142),(108,147),(123,147),(138,148),(152,141),(160,133)],
 120:[(162,138),(152,151),(138,153),(123,152),(108,153),(93,150),(83,141),(87,136),(97,144),(108,149),(123,148),(140,149),(150,143),(158,134)]}
BULB={5:ell(123,128,7,20),13:[(122,105),(130,115),(134,128),(131,142),(122,148),(115,142),(111,128),(114,114)],24:ell(123,128,11.5,13),28:ell(123,128,8,8)}
FOS={18:[(143,98),(143,75),(133,54),(150,52),(172,60),(178,72),(163,95)],24:[(144,100),(143,78),(133,59),(150,56),(175,63),(180,75),(165,98)],
 45:[(147,128),(142,104),(139.5,85),(131,67),(142,62),(165,64),(181,72),(178,88),(162,112),(152,130)],
 66:[(152,130),(147,104),(140,84),(128,68),(142,63),(181,64),(177,85),(167,110),(159,130)],
 77:[(156,116),(147,98),(139,78),(126,63),(142,60),(179,62),(174,90),(167,108)],
 88:[(163,103),(153,87),(141,74),(130,66),(145,62),(179,64),(174,92)],98:[(164,93),(158,88),(152,80),(150,70),(160,64),(172,68),(172,84)]}
mir=lambda P:{z:[(246-x,y) for x,y in p] for z,p in P.items()}
PIR={128:[(158,45),(175,60),(200,78),(228,95),(232,86),(200,66),(175,50)],141:[(153,42),(158,58),(175,74),(200,86),(228,92),(232,80),(200,66),(172,46)],
 152:[(149,42),(151,56),(165,76),(185,88),(215,90),(222,78),(195,62),(170,44)],162:[(146,42),(149,60),(163,80),(185,90),(212,88),(210,72),(185,56),(165,42)],
 173:[(145,48),(150,68),(163,84),(185,90),(202,82),(190,62),(168,45)],182:[(152,55),(158,72),(168,84),(175,80),(170,62),(160,50)]}
LEV={'R':{60:[(172,116),(158,112),(145,106),(136,96),(130,86),(126,78),(124,72)],72:[(180,112),(160,107),(146,101),(138,88),(135,75),(133,60),(131,45)],84:[(173,110),(162,106),(151,98),(143,82),(138,66),(138,50),(139,38)],
 96:[(170,100),(157,96),(149,85),(142,72),(139,60),(139,48),(141,36)],108:[(172,104),(161,93),(152,83),(144,72),(142,60),(141,48),(143,36)],120:[(168,95),(161,87),(154,78),(148,67),(144,56),(143,46),(146,34)],130:[(160,80),(156,74),(152,68),(149,62),(147,54),(146,46),(147,38)]},
 'L':{60:[(72,118),(84,116),(100,107),(110,96),(117,86),(121,78),(123,72)],72:[(62,118),(80,112),(100,103),(110,88),(114,75),(115,60),(116,45)],84:[(76,112),(92,106),(102,96),(107,84),(110,68),(110,50),(107,38)],
 96:[(78,91),(90,88),(101,83),(107,72),(108,58),(107,46),(105,36)],108:[(78,92),(90,88),(99,83),(104,72),(106,58),(105,46),(103,36)],120:[(79,88),(86,84),(95,77),(101,67),(102,56),(103,46),(100,34)],130:[(88,80),(91,74),(95,68),(98,62),(100,54),(101,46),(100,38)]}}
G=ndi.gaussian_filter((A+np.where(C>0,C,A))/2,.7)
def sheet(P):
    from scipy.interpolate import CubicSpline
    ys=sorted(P); R=[]
    for y in ys:
        p=np.array(P[y],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; R.append(CubicSpline(d,p)(np.linspace(0,d[-1],90)))
    R=np.array(R); yy=np.arange(ys[0],ys[-1]+.01,.5); S=np.stack([np.stack([np.interp(yy,ys,R[:,i,k]) for i in range(90)],1) for k in(0,1)],-1)  # y,i,(x,z)
    # snap along the normal to the darkest line, then smooth the shift
    t=np.gradient(S,axis=1); n=np.stack([-t[...,1],t[...,0]],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-6
    off=np.arange(-4,4.1,.5); cost=np.stack([ndi.map_coordinates(G,[S[...,0]+o*n[...,0],np.repeat(yy[:,None],90,1),S[...,1]+o*n[...,1]],order=1)+.012*abs(o) for o in off],-1)
    cost=ndi.gaussian_filter(cost,(3,3,0)); w=np.exp(-(cost-cost.min(-1,keepdims=True))/.02); sh_=(w*off).sum(-1)/w.sum(-1); sh_=ndi.gaussian_filter(sh_,(3,4)); S=S+sh_[...,None]*n
    m=np.zeros(sh,bool)
    for dx in(0,):
        q=np.round(np.stack([S[...,0],np.repeat(yy[:,None],90,1),S[...,1]],-1)).astype(int).reshape(-1,3); m[q[:,0],q[:,1],q[:,2]]=1
    b=ndi.binary_dilation(m,ndi.generate_binary_structure(3,1),iterations=1); b|=ndi.binary_dilation(m,iterations=2)&(sm<.45)&(Z<62)
    return b
rect=vol(RECT)&(Z>=40); rect[:,:,161:]=0; anal=vol(ANAL,lo=0,hi=44); inn=vol(INN,lo=0,hi=44)&anal
for z in range(40,45): rect[:,:,z]=0
ext=anal&~inn
lev=sheet(LEV['R'])|sheet(LEV['L'])
meso=vol(MESO); pro=vol(PRO); sv=vol(SVE,hi=123)&(sm<.62); bulb=vol(BULB)
hipR=(ts==39);hipL=(ts==38)
def oi(h,side):
    near=ndi.distance_transform_edt(~ndi.binary_closing(h,iterations=2)); m=(sm<.36)&(near>1.6)&(near<24)&(Z>28)&(Z<152)&(Y>72)&(Y<178)
    m&=(X>146)&(X<200) if side=='R' else (X<100)&(X>46)
    # medial side only
    hx=np.where(h,X,np.nan)
    out=np.zeros(sh,bool)
    for z in range(28,152):
        ys=[];xs=[]
        for y in range(60,190):
            r=np.where(h[:,y,z])[0]
            if len(r): ys.append(y); xs.append(r.min() if side=='R' else r.max())
        if len(ys)<5: continue
        xi=np.interp(np.arange(sh[1]),ys,xs)
        for y in range(72,178):
            if side=='R': out[:int(xi[y])+2,y,z]=1
            else: out[int(xi[y])-1:,y,z]=1
    m&=out; m=ndi.binary_opening(m,iterations=2); l,n=ndi.label(m); 
    if n: m=l==np.argmax(ndi.sum(m,l,range(1,n+1)))+1
    return ndi.binary_closing(m,iterations=2)
oiR,oiL=oi(hipR,'R'),oi(hipL,'L')
gm=(ts==40)|(ts==41)
def big(m,k=1):
    l,n=ndi.label(m); 
    if not n: return m
    s=ndi.sum(m,l,range(1,n+1)); return np.isin(l,np.argsort(s)[::-1][:k]+1)
pirR,pirL=[big(ndi.binary_opening(vol(p)&(sm<.42)&~gm,iterations=1)) for p in(PIR,mir(PIR))]
IIR={205:(164,128),194:(168,124),184:(169,116),173:(172,115),162:(178,118),152:(181,118)}; IIL={205:(73,122),194:(72,118),184:(71,113),173:(66,111),162:(64,114),152:(62,117)}
def tube(P,r=9):
    zs=sorted(P); m=np.zeros(sh,bool)
    for z in range(zs[0],zs[-1]+1):
        c=[np.interp(z,zs,[P[k][i] for k in zs]) for i in(0,1)]; m[:,:,z]=(X[:,:,0]-c[0])**2+(Y[:,:,0]-c[1])**2<r*r
    return m
iiR,iiL=[big(ndi.binary_opening(tube(P)&(Z>=166)&(A<.33),np.ones((2,2,1))),3) for P in(IIR,IIL)]
bl=ts==16; bl=ndi.binary_closing(bl,iterations=2); bl=bl|(ndi.binary_dilation(bl,iterations=4)&(sm<.6)); bl=ndi.binary_opening(bl,iterations=2); bl=big(ndi.binary_closing(bl,iterations=2)); 
for z in range(sh[2]): bl[:,:,z]=ndi.binary_fill_holes(bl[:,:,z])
col=((ts==15)|(tc==15))&(Z>160); sig=ndi.binary_dilation(ndi.binary_closing(col,iterations=2),iterations=3)&((sm<.6)|(sm>.86)|col); br=(sm>.8)&(Z>160)&ndi.binary_dilation(col,iterations=14)&(X>85)&(X<165)&(Y>108)
br=ndi.binary_opening(br,iterations=2); l_,n_=ndi.label(br|col); br=(l_==np.bincount(l_[col&(X<165)&(X>85)]).argmax())&(l_>0)
sig=sig|(ndi.binary_dilation(ndi.binary_closing(br,iterations=2),iterations=3)&(Z>160)); sig=big(ndi.binary_opening(sig,iterations=2),1)
fat=sm>.45
def ves(t): return big((ts==t)|(ndi.binary_dilation(ts==t,iterations=4)&(A<.3)&(Z>70)),2)
lev&=~((Y>121)&(Z>68))
fR,fL=[big(ndi.binary_opening(vol(P)&fat,iterations=1)) for P in(FOS,mir(FOS))]
L=[];S=np.zeros(sh,np.uint8)
def add(key,name,cat,tier,m,c=None):
    L.append((key,name,cat,tier,c)); return len(L),m
Q=[]
def put(*a): i,m=add(*a); Q.append((i,m))
r1,r2=62,128
put('rectum_low','Rectum: lower third','Organs','core',rect&(Z<r1),'#f59e0b')
put('rectum_mid','Rectum: middle third (with the tumour)','Organs','core',rect&(Z>=r1)&(Z<r2),'#d97706')
put('rectum_upper','Rectum: upper third','Organs','core',rect&(Z>=r2),'#fbbf24')
put('anal_canal_inner','Anal canal: lining and internal sphincter (draft)','Organs','core',inn,'#fb7185')
put('external_sphincter','External anal sphincter (draft)','Muscles','core',ext,'#e11d48')
put('levator_ani','Levator ani with puborectalis (draft)','Muscles','core',lev,'#22d3ee')
shell=ndi.binary_dilation(meso,np.ones((3,3,1)))&~ndi.binary_erosion(meso,np.ones((3,3,1)))
shell&=(Z>=80)&(Z<=163)
put('space_mesorectum_mr','Mesorectum (draft)','Spaces','core',meso,'#34d399')
put('mesorectal_fascia','Mesorectal fascia (draft)','Spaces','core',shell,'#f0abfc')
put('space_ischioanal_mr_right','Right ischioanal fossa (draft)','Spaces','core',fR); put('space_ischioanal_mr_left','Left ischioanal fossa (draft)','Spaces','core',fL)
put('prostate_rmr','Prostate (draft)','Organs','core',pro,'#60a5fa'); put('seminal_vesicles_rmr','Seminal vesicles (draft)','Organs','core',sv,'#a78bfa')
put('urinary_bladder_rmr','Bladder','Organs','core',bl,'#fde68a'); put('colon_sigmoid_rmr','Sigmoid colon (filled with gel)','Organs','core',sig); put('penile_bulb','Penile bulb (draft)','Organs','sup',bulb)
put('sacrum','Sacrum and coccyx','Bones','core',ts==18); put('hip_right','Right hip bone','Bones','core',hipR); put('hip_left','Left hip bone','Bones','core',hipL)
put('femur_right','Right femur (head and neck)','Bones','core',ts==37); put('femur_left','Left femur (head and neck)','Bones','core',ts==36)
put('external_iliac_artery_right','Right external iliac artery','Vessels','core',ves(27)); put('external_iliac_artery_left','Left external iliac artery','Vessels','core',ves(26))
put('external_iliac_vein_right','Right external iliac vein','Vessels','core',ves(29)); put('external_iliac_vein_left','Left external iliac vein','Vessels','core',ves(28))
put('internal_iliac_vessels_right','Right internal iliac vessels (draft)','Vessels','core',iiR); put('internal_iliac_vessels_left','Left internal iliac vessels (draft)','Vessels','core',iiL)
put('obturator_internus_right','Right obturator internus (draft)','Muscles','core',oiR); put('obturator_internus_left','Left obturator internus (draft)','Muscles','core',oiL)
put('piriformis_right','Right piriformis (draft)','Muscles','sup',pirR); put('piriformis_left','Left piriformis (draft)','Muscles','sup',pirL)
put('gluteus_maximus_right','Right gluteus maximus','Muscles','exp',ts==41); put('gluteus_maximus_left','Left gluteus maximus','Muscles','exp',ts==40)
put('iliopsoas_right','Right iliopsoas','Muscles','sup',ts==49); put('iliopsoas_left','Left iliopsoas','Muscles','sup',ts==48)
D={L[i-1][0]:(i,m) for i,m in Q}
order=['hip_right','hip_left','femur_right','femur_left','sacrum','gluteus_maximus_right','gluteus_maximus_left','iliopsoas_right','iliopsoas_left','piriformis_right','piriformis_left','obturator_internus_right','obturator_internus_left',
 'space_ischioanal_mr_right','space_ischioanal_mr_left','space_mesorectum_mr','mesorectal_fascia','penile_bulb','colon_sigmoid_rmr','urinary_bladder_rmr','prostate_rmr','seminal_vesicles_rmr','external_iliac_artery_right','external_iliac_artery_left','external_iliac_vein_right','external_iliac_vein_left','internal_iliac_vessels_right','internal_iliac_vessels_left',
 'levator_ani','external_sphincter','anal_canal_inner','rectum_upper','rectum_mid','rectum_low']
assert len(order)==len(L),(set(D)-set(order))
sm_keys=set(order)-{'mesorectal_fascia','levator_ani'}
for k in order:
    i,m=D[k]
    if k in sm_keys: m=ndi.gaussian_filter(m.astype(np.float32),(.9,.9,.9))>.5
    S[m]=i
# levator does not enter the bowel wall below; drop specks
for i in range(1,len(L)+1):
    m=S==i; l,n=ndi.label(m,np.ones((3,3,3)))
    if n>1:
        s=ndi.sum(m,l,range(1,n+1)); S[m&~np.isin(l,np.where(s>=max(40,.05*s.max()))[0]+1)]=0
for i,l in enumerate(L,1): print(i,l[0],'%.1f cc'%((S==i).sum()*.75**3/1000))
nib.save(nib.Nifti1Image(S,T.affine),'seg.nii.gz'); json.dump(L,open('labels.json','w'))
