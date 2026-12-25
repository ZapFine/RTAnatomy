import sys,subprocess,nibabel as nib,numpy as np,os
# crop_run.py task x0 x1 y0 y1 z0 z1 [tag] : run a task on a crop, paste back on the full grid
t=sys.argv[1]; b=list(map(int,sys.argv[2:8])); tag=sys.argv[8] if len(sys.argv)>8 else ''
im=nib.load('nii/hn68.nii.gz'); sh=im.shape; c=im.slicer[b[0]:b[1],b[2]:b[3],b[4]:b[5]]; f=f'nii/c_{t}{tag}.nii.gz'; nib.save(c,f); del c
p=subprocess.Popen(['TotalSegmentator','-i',f,'-o',f'seg/c_{t}{tag}.nii.gz','-ta',t,'-ml','-d','cpu','-nr','1','-ns','1'],stdout=open(f'log_{t}{tag}.txt','w'),stderr=subprocess.STDOUT,start_new_session=True)
import signal
def leftovers():
    # a killed worker leaves its children holding memory and the lock: end this run's own process group
    try: os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError: pass
try: rc=p.wait(timeout=2400)
except subprocess.TimeoutExpired: rc='timeout'
leftovers(); print('rc',rc)
if rc!=0: sys.exit(1)
o=np.zeros(sh,np.uint8); o[b[0]:b[1],b[2]:b[3],b[4]:b[5]]=np.asarray(nib.load(f'seg/c_{t}{tag}.nii.gz').dataobj); nib.save(nib.Nifti1Image(o,im.affine),f'seg/{t}{tag}.nii.gz')
