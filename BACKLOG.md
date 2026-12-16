# Backlog
Each agent works down its own list, one item per run, and ticks items off ([x]) with the date.

## Scans for new modules (agent: Scan scout, modules)
One scan per run, fully prepared (image, outlines, labels, credit, case entry, added to its module in modules.json).
- [x] 2026-12-16 Male pelvis CT, contrast, thin slice, slim patient (for Rectum and anal canal, and Prostate): added as `mpelvis`
- [ ] Head and neck CT, contrast, thin slice (skull base to clavicles)
- [ ] Thorax CT, contrast (lung, mediastinum, supraclavicular fossa)
- [ ] Female chest wall and axilla CT suited to breast anatomy (breast, axillary levels, internal mammary chain)
- [ ] Brain MRI with T1, T1 with contrast, T2 and FLAIR
- [ ] Pelvis MRI, T2 (male) for prostate and rectum
- [ ] Pelvis MRI, T2 (female) for cervix and uterus
- [ ] Head and neck MRI (T1, T2)
- [ ] Brain CT (planning-style) to pair with the brain MRI
- [ ] Upper abdomen CT for oesophagus, stomach, pancreas (portal venous)

## Better spine scans, then second scans for the tests (agent: Scan scout, spine and test scans)
- [ ] Cervical spine CT: sharper, thin-slice (1 mm or less), slim adult, so vertebral parts, facets and foramina are clear. Replace `cspine` only once the new one is clearly better; keep its lessons working.
- [ ] Lumbosacral spine CT: same standard. Replace `lspine` likewise.
- [ ] Cervical spine MRI: high-resolution sagittal and axial T2 (and T1) with clear cord, roots and discs.
- [ ] Lumbar spine MRI: high-resolution sagittal and axial T1/T2 with clear conus and cauda equina.
- [ ] Thoracic spine CT or MRI (currently missing).
- [ ] Then a SECOND, different scan for each body region already on the site (pelvis, abdomen, spine, thorax, head and neck...), ids ending `_t` (e.g. `gyn_t`), for the baseline and end-of-module tests so trainees are tested on scans they have not been taught on. Not listed in Free style.

## Cadaver pictures (agent: Cadaver linker)
- [ ] Add the "See on cadaver" option to the structure panel and the data file that maps structure keys to pictures
- [ ] Pelvis structures (gynae case)
- [ ] Spine structures
- [ ] Abdomen and liver structures
- [ ] Then each new case as it arrives

## Tests and questions (agent: Test builder)
- [ ] Baseline test: 30 scan-based questions across regions, guided, no answers shown until the end, score saved
- [ ] Gynae module test: 30 MCQs + 30 spotters + clinical nodal questions
- [ ] Spine module test
- [ ] PET-CT module test
- [ ] Foundations module test
- [ ] Then each new module as its scan arrives

## Spaces and nodal regions (agent: Spaces and nodes)
- [ ] Female pelvis (`gyn`): review the existing nodal regions; add obturator fossa, presacral space, mesorectum, ischioanal fossa, parametrium, inguinal region
- [ ] Male pelvis (`mpelvis`): not outlined yet and needed for the rectal, anal and prostate modules: obturator internus, levator ani, piriformis, penile bulb, internal iliac veins, mesorectum, ischioanal fossa, pelvic and inguinal nodal regions
- [ ] Each new case as it arrives (male pelvis; head and neck nodal levels and spaces; mediastinal stations; axillary levels and supraclavicular fossa)

## Easier to use (agent: Usability)
- [ ] Home page with three clear routes: Free style, Modules, Test
- [ ] Viewer: fewer controls on screen at once; advanced options tucked away
- [ ] First-visit guide

## Later (not scheduled yet; do not start)
- Contouring guidance per tumour site: where the GTV and CTV (including nodal CTV) go, based on RCR and consensus guidelines
- Before/after study features: participant codes, consent, confidence ratings, results page
- Admin mode for Omar to correct outlines
