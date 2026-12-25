# Scan scout scripts
Working scripts used to prepare `cspine` from Spinal-Multiple-Myeloma-SEG patient Myel_007. Paths inside are the agent's scratch paths: adjust before reuse.
- `d2n.py`: DICOM series to NIfTI (prints slice thickness, spacing, kernel).
- `build_cspine.py`: takes TotalSegmentator output (tasks `total`, `headneck_bones_vessels`, `headneck_muscles`) and splits each vertebra into body, pedicles, laminae, spinous, transverse and articular parts by geometry around the canal; adds facet joints, neural foramina, discs and transverse foramina. Keeps the old label ids and keys.
- `export.py`: crops, flips to the viewer's RAS order, maps HU to the case `lut`, writes the base64 gzip NIfTI parts, labels and case json.
Memory: TotalSegmentator neck tasks need the volume cropped to about 250 mm wide on an 8 GB machine.

# Head and neck CT (`headneck/`, 2026-12-17)
(Replaced on 2026-12-25: see `headneck2/` at the end of this file.)
Working scripts used to prepare `headneck` from VAREPOP-APOLLO patient AP-RMFZ (three series of one scan: axial, coronal and sagittal, each 2 mm). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse.
- `fetch_series.py`: downloads candidate series with idc-index. Do not name a script `dl.py`: the `gdcm` package imports a module called `dl`.
- `fuse.py`: resamples the three stacks onto one 0.8 mm grid and combines them in the Fourier domain, weighting each stack down along its own slice direction. Where a stack is missing (the axial stack stops at the hard palate; the de-face box) the others fill in.
- `crop.py`: crops and blanks outside the body. `run_ts.sh`: TotalSegmentator tasks (`total`, `headneck_bones_vessels`, `headneck_muscles`, `head_glands_cavities`, `head_muscles`). `craniofacial_structures` ran out of memory on 8 GB and then hung: not used.
- `mand.py`: splits the mandible from the TotalSegmentator skull (dense-bone connected pieces). `cyst.py`: traces the tongue base cyst by density.
- `merge.py`, `final.py`: build the label map, tidy it, write the site files. `site_add.py`: case row, viewer entry, search, module, notes.

## Lumbosacral spine CT (2026-12-17)
`lspine` from FDG-PET-CT-Lesions patient PETCT_a7b323b3fd (series 1.3.6.1.4.1.14519.5.2.1.36977117800601291809416134741679099433). Run in this order after `d2n.py` and TotalSegmentator `total` on the body crop (slices 130 to 745, columns 0 to 506, rows 114 to 454 of the full series):
- `grid.py`: crops to T11 to coccyx and resamples the slices (1 mm every 0.7 mm) to 0.89 mm cubes; CT cubic along z, masks nearest.
- `build_lspine.py`: splits each vertebra by geometry around the canal; adds facet joints, foramina and discs, including L5/S1. TotalSegmentator labels S1 separately: it is merged into `sacrum`.
- `export_lspine.py`: final trim, flips to the viewer's order, writes the site files.
Memory: on an 8 GB machine give TotalSegmentator the body crop only, one run at a time; a killed run can leave a worker holding memory.

## Thorax CT (`thorax/`, 2026-12-18)
`thorax` from CPTAC-STAD patient C3L-06707 (series 1.3.6.1.4.1.14519.5.2.1.2099.3754.309848837545063969358025963748, the same series as `mpelvis`). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch.py` (candidates), `d2n.py`, `look.py` and `ax.py` (overview pictures used to choose the scan).
- Chest part = series slices 390 to 812, rows 85 to 467 (`nii/th_ts.nii.gz`). `run_ts.sh`: TotalSegmentator `total` on it (11 minutes on 2 CPUs). `lung_vessels` ran out of memory on 8 GB and hung: not used. `run_ts2.sh`: `headneck_bones_vessels` and `headneck_muscles` on a 250 mm wide crop of the top 106 mm.
- `grid.py`: crop and resample to 1 mm cubes (CT cubic, labels nearest). `airway.py`: airway by region growing from the trachea (below -870 HU after a 3 mm mean filter; it leaks into the lungs at -860), carina = first slice going down with two separate lumens.
- `vessels.py`: pulmonary artery = the TotalSegmentator heart label above slice 128 of the working grid (there it is only the pulmonary trunk and arteries) plus bright branches; aorta cut flat where the arch closes; an azygos trace that failed (vein is 4 mm and faint) and is not used.
- `build.py` (label list, tidy), `export.py` (site files), `site_add.py` + `notes_thorax.py` (case row, viewer entry, search, module, notes). `ov.py`: overlay pictures for checking.
If torch is newer than timm expects (`torch.jit has no attribute interface`), run `pip install -U timm`.

## Cervical spine MRI: sequences (`cmri2/`, 2026-12-18)
`cmri2` from CMB-BRCA patient MSB-01896 (study 1.3.6.1.4.1.14519.5.2.1.50929836217105154400313409531803942562). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch_cmri.py` (candidate studies from the IDC index), `dcm2niix` (pip) to NIfTI, `look.py` and `ax.py` (overview pictures used to choose).
- `grid_cmri2.py`: every series onto one grid in the frame of the sagittal T2 (tilted 15 degrees like the acquisition), 0.7 x 0.45 x 0.45 mm, 96 x 111 x 192 mm, cropped behind the pharynx so no face is included. All series share one frame of reference; no registration was needed.
- TotalSegmentator `total_mr` (canal, discs) and `vertebrae_mr` (C1 to T3) on the 3D T2, CPU, one minute each. `build_cmri2.py`: cord and CSF split by signal, discs named by the two vertebrae they touch.
- `export_cmri2.py`: 8-bit with gamma on the T2-type sequences, background blanked, 64 grey levels (a third smaller to download). `site_cmri2.py`: files, case row, viewer entry, lesson `cmri-seq`. `ov.py`: overlay pictures.
- Not used but prepared the same way: axial T1 (8.7 MB) and axial fat-suppressed T1 after contrast.

## Lumbar spine MRI (`lmri/`, 2026-12-19)
`lmri` from CMB-LCA patient MSB-05756 (study 1.3.6.1.4.1.14519.5.2.1.265411991830984874834901334518081836357). The old scan (MSB-01772, L1 metastasis) is kept as `lmri2`. Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch.py` (candidate studies by the last 8 digits of the study UID, from a spine MRI list made from the IDC index), `dcm2niix` (pip), `ext.py` (extent, tilt and timing of each series), `look.py` and `mont.py` (overview pictures used to choose).
- `grid_lmri.py`: every series onto one grid in patient axes, 0.75 x 0.55 x 0.6 mm, 150 x 134 x 288 mm. The two axial blocks are tilted opposite ways (+15 and -11 degrees): they are joined with a 6 mm blend where they overlap behind the bodies, and leave a wedge with no data in front of L3/L4.
- TotalSegmentator `total_mr` and `vertebrae_mr`, each run on the gridded sagittal T2 and on the gridded axial T2 (CPU, about a minute each; needs `pip install -U timm`).
- `build_lmri.py`: axial-based outlines where axial slices exist, sagittal-based elsewhere; discs named by the two bones they touch; CSF = bright on T2 and dark on T1 near the canal outline; conus tip = where the dark tissue in the sac falls under 40% of the cord area above (slice 396, upper L1). `build2_lmri.py`: cord, conus (last 28 mm), roots (under 72% of the CSF brightness of that slice), CSF.
- `export_lmri.py t2,t1,t2fs,axt2`: 64 grey levels; four sequences are 29 MB. Axial T1 (11.7 MB) and coronal T2 (8.1 MB) are gridded the same way and were left out for size.
- `site_lmri.py`: case rows, viewer entries, search, module, lesson `lmri-detail`, moves lesson `lmri-seq` and the metastasis question to `lmri2`. `gv.py`, `nv.py`: overlay pictures. `shots.py`: phone-size screenshots of a scan and its lesson steps.

## Breast and axilla CT (`breast/`, 2026-12-19)
`breast` from FDG-PET-CT-Lesions patient PETCT_987c8a1160 (series 1.3.6.1.4.1.14519.5.2.1.207079276469207934552970270204910797138, "GK p.v.1 WF s"). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch.py` (CT and lesion mask for each candidate), `conv.py` (to NIfTI with `../d2n.py`; counts the dataset's lesion voxels), `les.py` (where the lesions are), `look.py` and `look2.py` (overview pictures used to choose).
- Chest part = series slices 690 to 1119, rows 61 to 432 (`nii/br_ts.nii.gz`). `run_ts.sh`: TotalSegmentator `total`, `breasts`, `trunk_cavities` on it. `run_ts2.sh`: the two neck tasks on a 250 mm wide crop of the top 112 mm.
- `abdominal_muscles` (pectoralis major, serratus anterior, latissimus dorsi, trapezius) works at 0.75 mm and runs out of memory on 8 GB, on the whole chest and on each half. `run_ts3.sh` and `run_ts4.sh` run it on six blocks (right and left, three levels, with overlap), about 5 minutes each; `asm.py` joins them. Run nothing else heavy at the same time: a killed worker leaves TotalSegmentator hanging with no error.
- `thigh_shoulder_muscles` (pectoralis minor, subscapularis, deltoid, teres major) needs a licence key: not used.
- `grid.py`: resample to 1 mm cubes (CT cubic, labels nearest). `vessels.py 55 80 18`: internal mammary vessels (small bright dots in a strip beside the sternum, joined along the scan). Its axillary and subclavian vein trace is patchy and is NOT used.
- `pecmin.py 1 45 60 14`: pectoralis minor = muscle-density tissue between the back of pectoralis major and the rib cage, then grown through unlabelled muscle; pectoralis major grown the same way from its label.
- `build.py` (label list, breast split and trim, heart and pulmonary artery split, tidy), `export.py` (site files; drops the bottom 46 mm), `site_add.py` + `notes_breast.py` (case row, viewer entry, search, module, notes). `ov.py`: overlay pictures; `shot.py`: phone screenshots in three planes.

## Brain MRI (`brain/`, 2026-12-20)
`brain` from CPTAC-LUAD patient C3L-01330 (staging brain MRI, 1.5 T, GE). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `find_studies.py` (CC BY 4.0 brain MR studies in IDC outside the glioma collections), `list_series.py`, `fetch.py`, `dcm2niix` (pip), `mont.py` (overview pictures used to choose).
- `reg.py` (rigid registration of the 2D T1, T2 and FLAIR to the 3D T1 + contrast, SimpleITK, on a first unregistered grid) then `grid2.py 0.8` (every series onto one RAS grid of 0.8 mm cubes with that move applied).
- FastSurfer (git clone of Deep-MI/FastSurfer; checkpoints from zenodo.org records 10390573 and 11184216, md5 checked): `PYTHONPATH=fs python3 fs/FastSurferCNN/run_prediction.py --t1 <3D T1> --sd fso --sid s1 --device cpu --viewagg_device cpu --threads 2 --batch_size 1 --vox_size 1` (10 minutes; without `--vox_size 1` it works at 0.5 mm and asks for 21 GB). HypVINN: `HypVINN/run_prediction.py --t1 fso/s1/mri/orig.mgz ... --reg_mode none` (10 minutes; give it the 1 mm orig, not the 0.5 mm scan). Start long runs with `setsid nohup ... &` so a shell timeout does not kill them. `fs2grid.py` puts the results on the grid.
- `eyes.py` (globes: dark on T1, bright on T2), `optic.py` (optic nerves, chiasm and front of the tracts: least-cost path through nerve-like signal between hand-placed points), `build.py` (label list; lobes are switched off because the cortex split failed on this contrast scan), `deface.py` (face in front of and below the eyes blanked), `export.py` (64 grey levels, 19.6 MB for four sequences), `site_brain.py` + `notes_brain.py`. `ov.py`, `ovz.py`, `multi.py`: overlay pictures; `shot.py`: phone screenshots.

## Prostate MRI (`pmri/`, 2026-12-21)
`pmri` from Prostate-MRI-US-Biopsy patient 0486 (3D T2 SPACE series 1.3.6.1.4.1.14519.5.2.1.183784690593957789236398110135064978901, plus ADC and calculated b 1400 from the same study). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch.py` (nine candidate T2 series, men aged 50 to 62), `dcm2niix` (pip), `look.py` and `mont.py` (overview pictures used to choose). All T2s in this collection are 17 cm wide and 9 cm long (prostate field of view only).
- `seg.py`: the collection's own DICOM SEG outlines (radiologist's prostate and biopsy target; AIMI prostate) onto the T2 grid. The radiologist's prostate is used; AIMI is a little generous.
- TotalSegmentator `total_mr` on the native T2 (CPU, under a minute). `download.pytorch.org` is blocked: `pip install TotalSegmentator` pulls torch from PyPI, then `pip install -U timm`.
- `b2.py`: peripheral zone (bright on T2, back half of each slice, outside the dark central blob) and seminal vesicles (fluid brighter than urine behind the bladder, slices 41 to 55, walls added by dilation). `build.py`: rectal wall by signal around the TotalSegmentator lumen, anal canal as a disc of non-fat tissue on a line running down and back; label list. Obturator internus and penile bulb were tried and dropped (box-shaped leak; bottom slices blurred).
- `export.py`: drops the 6 lowest slices (slab-edge blur), z resampled 1.5 to 0.75 mm, ADC and DWI resampled by their affines (same frame, no registration needed), 64 grey levels, 13.4 MB. `site_pmri.py` + `notes_pmri.py`; `ov.py`, `ov3.py`: overlays; `shot.py`: phone screenshots.

## Female pelvis MRI (`gmri/`, 2026-12-25)
`gmri` from CMB-CRC patient MSB-06236 (study ending ...055959006841, Philips Ingenia 1.5 T). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `fetch.py` (candidate T2 series), `dcm2niix` (pip), `look.py`, `sag.py`, `ax.py`, `mont.py`, `bigm.py` (pictures used to choose and to place polygons; `bigm.py` draws grid lines with voxel numbers).
- `og.py 0.75 ax,adc,b800`: every series onto one grid in the frame of the axial T2 (tilted 19 degrees about left-right), RAS order. `reg.py`: rigid check between series (only 1 to 1.5 mm global shift, but the bladder and uterus moved between the sagittal, axial and T1 series, so those were not used).
- TotalSegmentator `total_mr` on the gridded axial T2 (CPU, about a minute).
- `tract.py`: polygons on key axial slices for the uterus, cervix and vagina, shape-interpolated (signed distance). `tract2.py`: trimmed to tissue darker than fat (fat about 0.7, myometrium 0.4 of the 99.5th percentile), holes filled. `build_ax.py`: label map; cervix = z 61 to 88 behind a line 22 voxels in front of the canal; endometrium = largest bright part inside the body.
- `export.py`: smooths each label, keeps the largest piece of each organ, 64 grey levels, site files. `site_gmri.py` + `notes_gmri.py`: case row, viewer entry, search, modules, notes. `shot.py`: phone screenshots.
## Thoracic spine CT (`tspine/`, 2026-12-25)
`tspine` from FDG-PET-CT-Lesions patient PETCT_ea6c621616 ("GK p.v.1 WF s", 1 mm every 0.7 mm). Paths inside are the agent's scratch paths (`/root/w`): adjust before reuse. Order:
- `../d2n.py`, then TotalSegmentator `total` on series slices 590 to 1131, columns 40 to 471, rows 60 to 454 (`nii/t_ts.nii.gz`, 28 minutes on 2 CPUs).
- `grid.py 105 335 150 395 8 513`: crop and resample to 0.84 mm cubes. `build.py`: grows ribs to the spine (watershed through bone > 150 HU), splits T1 to T12 by geometry, facets, foramina, discs, costovertebral and costotransverse joints; 8-bit map is nearly full (245 ids), so only a few non-spine outlines. `export.py 24 58` (fig range), `site_add.py` (files, case row, viewer entry, search, module, notes, lesson). `ov.py`: overlay pictures (`zoom=` and key patterns). Screenshots with `../lmri/shots.py tspine tspine-detail`.

## Rectal MRI (`rmri/`, 2026-12-25)
`rmri` from CMB-CRC patient MSB-01262 (three T2 BLADE series, one frame, no registration needed). Paths inside are scratch paths (`/root/rc`). Order: `get.py` (candidates), `dcm2niix`, `look.py` and `mont.py` (pictures used to choose), `grid.py` (0.75 mm RAS grid), TotalSegmentator `total_mr` on the gridded axial and coronal, `big.py` (large pictures with voxel grid lines, used to place polygons), `build.py` (outlines), `export.py`, `site_rmri.py`, `notes_rmri.py`, `lessons_rectal.py` (lessons, module row, landmarks), `shots.py` (phone screenshots of each lesson step). Test: `tools/test_builder/mcq_rectal.py`, `build_rectal.py`.
## Head and neck CT, second version (`headneck2/`, 2026-12-25)
`headneck` from CPTAC-CM patient C3L-06113, series 1.3.6.1.4.1.14519.5.2.1.2099.3159.274480269778397244400706671478 ("Neck 0.75 B20s"). Scratch paths are `/root/wi`: adjust before reuse. Order:
- `../d2n.py`; crop to columns 66 to 456, rows 56 to 400, slices 66 to 537 and blank everything outside the body (as in `headneck/crop.py`), saved as `nii/hn.nii.gz`; then `grid.py` (resample to 0.68 mm cubes).
- `run2.sh` + `crop_run.py`: TotalSegmentator tasks on blocks, pasted back on the full grid. On this 8 GB machine the neck tasks on the whole grid run out of memory, and a killed run leaves a child holding memory and the lock: `crop_run.py` ends its own process group.
- `build.py` (+ `fixes.py`, `track.py`): merges tasks, splits the mandible by watershed, traces the carotids by brightness, writes the site files with `--write`. Needs the previous labels file as `labels_old.json`.
- `../../spaces/build_headneck.py --write` (nodal levels), `site_text.py` (credit, notes, search), `../../test_builder/build_baseline.py`.
