# Scan scout scripts (cervical spine CT, 2026-12-16)
Working scripts used to prepare `cspine` from Spinal-Multiple-Myeloma-SEG patient Myel_007. Paths inside are the agent's scratch paths: adjust before reuse.
- `d2n.py`: DICOM series to NIfTI (prints slice thickness, spacing, kernel).
- `build_cspine.py`: takes TotalSegmentator output (tasks `total`, `headneck_bones_vessels`, `headneck_muscles`) and splits each vertebra into body, pedicles, laminae, spinous, transverse and articular parts by geometry around the canal; adds facet joints, neural foramina, discs and transverse foramina. Keeps the old label ids and keys.
- `export.py`: crops, flips to the viewer's RAS order, maps HU to the case `lut`, writes the base64 gzip NIfTI parts, labels and case json.
Memory: TotalSegmentator neck tasks need the volume cropped to about 250 mm wide on an 8 GB machine.
