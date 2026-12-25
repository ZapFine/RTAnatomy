"""Working grid for tspine: crop of t_ts (TotalSegmentator input), z resampled 0.7 -> 0.89 mm (cubes). CT cubic along z, masks nearest.
t_ts = PETCT_ea6c621616 series slices 590-1131, columns 40-471, rows 60-454."""
import numpy as np, nibabel as nib, os, json, sys
from scipy import ndimage as ndi
W = '/root/w'
X0, X1, Y0, Y1, Z0, Z1 = [int(v) for v in sys.argv[1:7]]
im = nib.load(f'{W}/nii/t_ts.nii.gz'); a = np.asarray(im.dataobj[X0:X1, Y0:Y1, Z0:Z1]).astype(np.float32)
sx, sy, sz = [float(v) for v in im.header.get_zooms()[:3]]
N = a.shape[2]; M = int(round((N - 1) * sz / sx)) + 1; nz = (N - 1) * sz / (M - 1)
zc = np.arange(M) * (N - 1) / (M - 1)
co = ndi.spline_filter1d(a, 3, axis=2, mode='mirror')
ct = np.empty(a.shape[:2] + (M,), np.int16)
gx, gy = np.meshgrid(np.arange(a.shape[0]), np.arange(a.shape[1]), indexing='ij')
for i, z in enumerate(zc):
    ct[:, :, i] = np.clip(np.rint(ndi.map_coordinates(co, np.array([gx, gy, np.full(gx.shape, z)]), order=3, prefilter=False, mode='mirror')), -1024, 3071)
aff = np.diag([-sx, -sy, nz, 1.0])
os.makedirs(f'{W}/seg/work', exist_ok=True)
nib.save(nib.Nifti1Image(ct, aff), f'{W}/nii/work.nii.gz'); print(ct.shape, sx, sy, nz)
zi = np.rint(zc).astype(int)
for f in sorted(os.listdir(f'{W}/seg/total')):
    m = np.asarray(nib.load(f'{W}/seg/total/{f}').dataobj[X0:X1, Y0:Y1, Z0:Z1]) > 0
    if m.any(): np.save(f'{W}/seg/work/{f[:-7]}.npy', np.packbits(m[:, :, zi]))
json.dump(dict(shape=list(ct.shape), crop=[X0, X1, Y0, Y1, Z0, Z1]), open(f'{W}/seg/work/_grid.json', 'w'))
print(len(os.listdir(f'{W}/seg/work')))
