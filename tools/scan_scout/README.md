# Scan scout scripts
Working scripts used to prepare `cspine` from Spinal-Multiple-Myeloma-SEG patient Myel_007. Paths inside are the agent's scratch paths: adjust before reuse.
- `d2n.py`: DICOM series to NIfTI (prints slice thickness, spacing, kernel).
- `build_cspine.py`: takes TotalSegmentator output (tasks `total`, `headneck_bones_vessels`, `headneck_muscles`) and splits each vertebra into body, pedicles, laminae, spinous, transverse and articular parts by geometry around the canal; adds facet joints, neural foramina, discs and transverse foramina. Keeps the old label ids and keys.
- `export.py`: crops, flips to the viewer's RAS order, maps HU to the case `lut`, writes the base64 gzip NIfTI parts, labels and case json.
Memory: TotalSegmentator neck tasks need the volume cropped to about 250 mm wide on an 8 GB machine.

# Head and neck CT (`headneck/`, 2026-12-17)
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
