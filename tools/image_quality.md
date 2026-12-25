# Image quality: ranking and ideas (image quality agent, 2026-12-25)

Every scan was opened in the viewer at 390 px (phone, 2x pixels) and 1280 px and looked at in the planes it offers. Pictures can be remade with `python3 tools/shot_all.py OUTDIR [case ...]`.
Ranked from worst to best by how clearly a trainee can see the anatomy the scan is there to teach.

| Rank | Case | Grid | What a user sees | Action |
|---|---|---|---|---|
| 1 (worst) | `headneck` (old scan, AP-RMFZ) | 0.8 mm, from 2 mm slices | Head poked forward, almost no fat between structures, vessels only a little brighter than muscle, dental streaks at C1/C2, 3 cm tongue base cyst, top part built from sagittal images only | REPLACED, see below |
| 2 | `mpelvis` | 1 mm | Grainy soft tissue: prostate, bladder neck and levator ani are the same speckled grey; empty bladder | See "Noise" below |
| 3 | `liver` | 1 mm, from 2.5 mm slices | Good axials; coronal and sagittal show steps; stomach full of dense contrast; liver tumour | Next to replace: candidates below |
| 4 | `pet` | 2.5 mm | CT is soft when enlarged, but the grid suits PET | Leave. A second, finer CT is possible |
| 5 | `lmri`, `cmri2` | in-plane 0.3 to 0.45 mm | Very good in the plane each sequence was taken in; a blur if the user turns a sagittal sequence to axial | Viewer idea 3 |
| 6 | `wspine` | 36 slices | Sagittal only, fine for its job | Leave |
| 7 | `thorax` | 1 mm | Clear vessels and mediastinum; streaks at the shoulders, some grain | Viewer idea 2 |
| 8 | `breast` | 1 mm | Clear, some grain | Viewer idea 2 |
| 9 | `lmri2`, `cmri` | 0.6 to 1 mm | Clear cord and roots; dark at the front away from the coil | Leave |
| 10 | `brain` | 0.8 mm | T1 with contrast is sharp in all planes; other sequences blocky off-axial | Leave |
| 11 | `cspine`, `lspine`, `tspine` | 0.6 to 0.9 mm | Sharp bone | Leave |
| 12 | `gyn` | 1 mm | Smooth, good contrast. The couch shows as two white lines | Could blank the couch |
| 13 (best) | `gmri`, `pmri` | 0.66 to 0.75 mm | Excellent axial T2 | Leave |

## Ideas for the viewer (for the layout agent: not done here)
1. **Zoom to the body.** On a phone an axial slice fills only about 40% of the scan box: the picture is fitted by width, with black above and below. Pinch to zoom and drag, or a double tap that zooms 2x on the tapped point, would help clarity more than any new scan. Structures under 1 cm are only a few millimetres on the glass now. Also drop black margins: fit to the body on the slice, not to the whole grid.
2. **Thicker slices for soft tissue.** Averaging the slice with one neighbour on each side (3 mm slab, as in routine reporting) in the soft tissue window cuts grain by roughly a third on `mpelvis`, `thorax` and `breast` with little loss of detail. Keep single slices for the bone and lung windows. Data stays unchanged.
3. **Match plane and sequence.** On `lmri` and `cmri2`, choosing Axial while a sagittal sequence is showing gives a blur. Switch to the axial sequence at the same time (and back), or show "Best seen on Axial T2".
4. **Smoother enlargement.** `drawImage` is already smoothed; add `ctx.imageSmoothingQuality = 'high'`. A step beyond: enlarge the grey values 2x with bicubic interpolation before the window is applied, which avoids jagged bone edges.
5. **Sharpening:** try a very light unsharp mask in the bone window only. Do not sharpen soft tissue: it brings the grain up.
6. **Window per region.** One soft window (-160 to 240) is used everywhere. Narrower ones separate soft tissue better: neck about -100 to 200, liver and pelvis about -75 to 175.
7. **Rubbing labels.** "Superior" and "Inferior" sit on top of tall scans (`gyn`, `tspine`, `headneck` in coronal). Move them outside the picture or fade them.

## What was done and tried
- **`headneck` replaced** with CPTAC-CM C3L-06113 (CC BY 4.0): true 0.75 mm slices instead of 2 mm, normal head position, fat between every structure, bright arteries and veins of different brightness, no dental streaks, no cyst, orbits included. Still has the provider's black block over the middle of the face. With this scan `headneck` moves from worst to the top group.
- **Noise reduction on `mpelvis` was tried and not used.** Light 3D non-local means made very little visible difference (the grain is streaky, so it is kept as if it were structure). The images are unchanged.
- **Better male pelvis found, not yet prepared:** CPTAC-LSCC C3N-04162 (man aged 46, venous phase, 1 mm slices every 0.8 mm, 0.76 mm pixels, CC BY 4.0). Smoother, full bladder (as for planning), gas in the rectum, clear seminal vesicles. A thin wire or line shows at the edge. Runner-up C3N-03670 (CPTAC-PDA, man aged 60, arterial phase, full bladder). Not swapped now because the prostate and rectal agents are working on `mpelvis`.
- **Liver candidates looked at:** C3N-00380 (woman aged 57; plain, arterial and venous phases, all 1 mm every 0.8 mm) and C3N-02040 (woman aged 47; arterial and venous). Both are grainier than the current scan on axials and better only on side views, so neither is clearly better. C3N-01361 is too noisy; C3N-01219 has a large mass by the aorta.
- **Upper abdomen idea:** the new neck patient (C3L-06113) also has a 0.75 mm venous-phase body CT with a smooth kernel (series "Venous Phase 0.75 B10f"), not yet looked at.
