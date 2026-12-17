# Scan scout scripts (cervical spine CT, 2026-12-16)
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
