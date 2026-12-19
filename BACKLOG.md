# Backlog
Each agent works down its own list, one item per run, and ticks items off ([x]) with the date.

## Scans for new modules (agent: Scan scout, modules)
One scan per run, fully prepared (image, outlines, labels, credit, case entry, added to its module in modules.json).
- [x] 2026-12-16 Male pelvis CT, contrast, thin slice, slim patient (for Rectum and anal canal, and Prostate): added as `mpelvis`
- [x] 2026-12-17 Head and neck CT, contrast (skull base to clavicles): added as `headneck` (VAREPOP-APOLLO AP-RMFZ). A compromise scan: 2 mm source images, face removed, a tongue base cyst and dental streaks.
  - Found: IDC has no head and neck CT with the face intact (the head and neck collections are not public there; other neck CTs have the head blanked or are 3 mm). Swap this scan if a better one turns up from another open source.
- [x] 2026-12-18 Thorax CT, contrast (lung, mediastinum, supraclavicular fossa): added as `thorax` (CPTAC-STAD C3L-06707, the same patient as `mpelvis`; cricoid to lung bases, 1 mm). Arms are down, so there are streaks at the shoulders.
  - Found: the azygos vein could not be traced (4 mm wide and faint in this contrast phase). It matters for stations 4R and 10R: draw it by hand in admin mode or with the nodal stations.
  - Found: no open tool here gives heart chambers, coronary arteries, pectoral muscles or the subclavian and axillary veins (the TotalSegmentator tasks for them need a licence key: free for academic use, but Omar would have to register for it).
  - Found for the breast scan: CPTAC-PDA C3L-04495 (woman aged 36, slim, 0.625 mm slices, bright arteries) starts only 13 mm above the lung apices and has a 340 mm field of view, so check the axillae and supraclavicular fossae before using it. CPTAC-CM C3N-02040 (woman aged 47) has abnormal left hilar tissue. Other women to look at: CPTAC-UCEC C3L-01246, C3L-05849, C3N-01219; CPTAC-CM C3L-06435.
  - Rejected for the thorax: C3L-06706 (small nodules at the left apex), C3N-02324 (right axillary mass and heavy streaks), C3N-03232 (aged 20: almost no mediastinal fat, 2 mm slices), C3L-04495 (no neck above the apices).
- [x] 2026-12-19 Female chest wall and axilla CT for breast anatomy: added as `breast` (FDG-PET-CT-Lesions PETCT_987c8a1160, woman aged 47, arms up, 1 mm slices, C6 to lung bases, 25.6 MB).
  - Found: no open planning CT on a breast board turned up; this is a PET-CT with the arms up, lying flat. All 1 mm scans of women in this collection have some disease; this one has it only near the right hip.
  - Found: the axillary and subclavian veins are too faint in this contrast phase to trace by density (right side: dense contrast and streaks; left: same brightness as muscle). They are needed for the axillary levels: draw by hand in admin mode or with the nodal volumes.
  - Found: pectoralis minor, subscapularis, deltoid and teres major, the heart chambers and the coronary arteries (left anterior descending) all need TotalSegmentator tasks with a licence key (free for academic use; Omar would have to register). Pectoralis minor is a density draft for now.
  - Found: TotalSegmentator 2.18 has open tasks `breasts` and `abdominal_muscles` (pectoralis major, serratus anterior, latissimus dorsi, trapezius). The second needs the scan cut into blocks on this 8 GB machine. It could add pectoral and chest wall muscles to `thorax` too.
  - Rejected: PETCT_f1501b1f45 (marked lesions at both sides of the chest wall), PETCT_1f6b6b0548 (aged 38, very little breast tissue, lesion in the neck), PETCT_62011ff15b (thyroid mass, head cut at the shoulders), PETCT_3fd361ec14 (left apical lung mass), PETCT_74bbceaeeb (one arm down, rotated), PETCT_4076ea9a15 (lesions in the chest, only 2 cm of neck), PETCT_8b74860ce6 (widespread disease).
- [ ] Brain MRI with T1, T1 with contrast, T2 and FLAIR
- [ ] Pelvis MRI, T2 (male) for prostate and rectum
- [ ] Pelvis MRI, T2 (female) for cervix and uterus
- [ ] Head and neck MRI (T1, T2)
- [ ] Brain CT (planning-style) to pair with the brain MRI
- [ ] Upper abdomen CT for oesophagus, stomach, pancreas (portal venous)

## Better spine scans, then second scans for the tests (agent: Scan scout, spine and test scans)
- [x] 2026-12-16 Cervical spine CT: replaced `cspine` with Spinal-Multiple-Myeloma-SEG patient Myel_007 (sharp kernel, 0.9 mm slices at 0.6 mm spacing, kept at full resolution). Lessons, notes and questions use the same label keys.
  - Found: in IDC almost every other neck CT has the head blanked or cut off above C2/C3 (de-facing), is 1.5 mm or thicker, or has a tiny field of view. If a diagnostic-dose thin neck CT with C1 and the skull base appears later, swap again.
  - Found: FDG-PET-CT-Lesions (CC BY 4.0) has diagnostic contrast CT at 1 mm slices (series "GK p.v.1 WF s", e.g. PETCT_a7b323b3fd, man aged 20; PETCT_8b74860ce6, woman aged 21). Head is removed above about C4, but lumbar and thoracic spine are complete: good first candidates for the next two CT items and for `_t` test scans.
  - Blocked hosts: storage.googleapis.com (extra IDC index tables with slice thickness), openneuro.org, zenodo.org (needed for the MRI items if IDC has nothing good enough).
- [x] 2026-12-17 Lumbosacral spine CT: replaced `lspine` with FDG-PET-CT-Lesions patient PETCT_a7b323b3fd (man aged 20, diagnostic contrast CT, 1 mm slices every 0.7 mm, resampled to 0.89 mm cubes, T11 to coccyx). Same label keys; L5/S1 disc, facets and foramina added; lung bases dropped (not in the field).
  - Found: the scan is 31.6 MB to download (three parts), a little over the 30 MB aim. Trim the top or sides if phones struggle.
  - Found: no open thin-slice lumbar CT with a sharp bone reconstruction AND low noise turned up; this one is a soft-tissue reconstruction. Swap again if one appears.
  - Found: quadratus lumborum, piriformis and the sacral foramina are not outlined on `lspine`; the lesson mentions them.
  - Found for test scans: PETCT_ea6c621616 (man aged 30, same protocol) looked clean and is a candidate for `lspine_t`; PETCT_8b74860ce6 (woman aged 21) has a curved or rotated spine, so not for spine teaching.
- [x] 2026-12-18 Cervical spine MRI: replaced `cmri2` (the sequences scan) with CMB-BRCA patient MSB-01896: sagittal T2, T1, STIR and T1 after contrast at 0.3 to 0.4 mm pixels, axial T2 at 0.4 mm, and a 3D T2 with 1 mm slices. Same label keys; lesson `cmri-seq` updated (new contrast step and 3D T2 step).
  - Kept `cmri` as it is: it is already a 0.6 mm research scan with hand-drawn rootlets, and nothing open that I could reach shows the cord and rootlets better. Its limit is width (43 mm): no foramina or muscles.
  - Lost: the new scan has no T2* (gradient echo) sequence, so the T2* step is now text only. CMB-MML patient MSB-03406 has an axial T2* (mFFE) if a picture is wanted again.
  - Found: the same study has axial T1 and axial fat-suppressed T1 after contrast (left out to keep the scan at 31 MB).
  - Found: the vertebra outlines stop at the edge of the 3D T2 (54 mm wide). No foramina, facet joints, vertebral arteries or neck muscles are outlined on any cervical MRI yet.
  - Found: OpenNeuro files can be read through s3.amazonaws.com/openneuro.org (allowed); openneuro.org itself, zenodo.org and the spine-generic data store are still blocked. Other IDC cervical MRIs looked at: MSB-06305 and MSB-03127 (3D COSMIC axials, but 3.5 to 4 mm sagittals), MSB-03808, AP-R45K (axials only).
- [x] 2026-12-19 Lumbar spine MRI: replaced `lmri` with CMB-LCA patient MSB-05756: sagittal T2, T1 and fat-suppressed T2 at 0.3 to 0.4 mm pixels and axial T2 at 0.45 mm pixels from the sacrum to L1 (4 mm slices every 5 mm). Wider than the old scan (150 mm, so psoas, back muscles and kidneys show) and the roots are clear dots on the axial T2. Same label keys, plus kidneys; no `lesion_L1`.
  - Kept the old scan (MSB-01772, L1 metastasis, contrast) as a new case `lmri2`, "Lumbar spine MRI: sequences": lesson `lmri-seq` and the metastasis question need a lesion and contrast, which the new scan does not have. Omar to say if he would rather drop it.
  - Found: the new scan has no 3D sequence, so each sequence is sharp in its own plane only, and the axial T2 stops at L1 (blank above) with a wedge of no data in front of L3/L4 where the two tilted blocks part.
  - Found: its discs are dark and the canal looks a little narrow at L4/5 (wear and tear). No open lumbar MRI I could reach was both high resolution and free of degenerative change; MSB-05714 (3D T2 Cube) and MSB-04415 were the runners-up.
  - Found: axial T1 and coronal T2 of the same visit are ready (20 MB more) if wanted. Not outlined on any lumbar MRI yet: facet joints, foramina, exiting roots, quadratus lumborum, iliac vessels.
  - Baseline test: questions b16 to b18 moved to new slices of the new scan; test version raised to 2.
- [ ] Thoracic spine CT or MRI (currently missing).
- [ ] Then a SECOND, different scan for each body region already on the site (pelvis, abdomen, spine, thorax, head and neck...), ids ending `_t` (e.g. `gyn_t`), for the baseline and end-of-module tests so trainees are tested on scans they have not been taught on. Not listed in Free style.

## Cadaver pictures (agent: Cadaver linker)
- [x] 2026-12-17 Add the "See on cadaver" option to the structure panel and the data file that maps structure keys to pictures. Built (`site/cadaver.json`, `site/cadaver/`, button and full-screen panel in viewer.html, credits on About, checks in tools/check.py). Seeded with 7 keys from two pictures: aorta, inferior vena cava, kidney, iliopsoas (psoas), sacrum, sacral foramina, sacral promontory.
  - Found: the Bassett pictures could not be fetched (lane.stanford.edu is blocked) and the ExamTheatre repo was not attached to this run, so the seed pictures are from Wikimedia Commons (Anatomist90, CC BY-SA 3.0). Bassett licence is CC BY-SA 4.0, so it can be used once the host is allowed.
  - Found: upload.wikimedia.org rate-limits this network heavily (most downloads refused with "too many requests"); fetch slowly, one picture a minute.
  - Candidates on Commons to look at next (all Anatomist90, CC BY-SA 3.0, not yet viewed unless noted): Female_pelvic_cavity.jpg, Anatomical_dissection_of_the_pelvic_cavity.jpg, Bladder.jpg, Common_iliac_artery.jpg, Internal_iliac_arteries.jpg, Uterine_artery.jpg, Coxal_bone_-_lateral_view.jpg, Coxal_bone_-_medial_view.jpg, Acetabulum.jpg, Branches_of_lumbar_plexus.jpg. Several pictures in this set are of fetal specimens: check each and say so, or leave out.
- [ ] Pelvis structures (gynae and male pelvis cases): part done.
  - [x] 2026-12-18 Linked 12 more keys from five Commons pictures (Anatomist90, CC BY-SA 3.0): uterus, urinary_bladder, rectum (Female pelvic cavity); common, internal and external iliac arteries, common iliac vein (Internal iliac arteries); ischial_spine, ischial_tuberosity, obturator_foramen (Coxal bone, lateral view); sacroiliac_joint (Coxal bone, medial view); acetabulum (Acetabulum). 19 keys linked in all.
  - [x] 2026-12-19 Linked 6 more keys from the two hip bone pictures already on the site (no new pictures): hip (whole bone, male pelvis scan), ilium, ischium, pubis (lateral view); iliac_crest, pubic_symphysis (symphysial surface, medial view). 25 keys linked in all.
  - Viewed and not used: Bladder.jpg (the same dissection and view as Female pelvic cavity, adds nothing); Anatomical_dissection_of_the_pelvic_cavity.jpg (numbered key, adds nothing).
  - Downloaded, held back: Obturator_internus_muscle.jpg (Anatomist90). It shows the obturator internus tendon, quadratus femoris and the sciatic nerve in the deep gluteal region. Not linked because Commons refused the licence lookup for this file all night. Next run: read its licence from the Commons API, download again and link `obturator_internus` (ring at about 0.51, 0.345, the labelled arrow tip). Say in the text that it shows the tendon outside the pelvis, not the belly on the pelvic side wall.
  - Still to find a picture for: external and internal iliac veins, gluteal muscles, femoral head and trochanters, prostate, seminal vesicles, anal canal, femoral vessels, sigmoid colon; piriformis, levator ani, obturator nerve, sacral plexus (the last four are not outlined on `gyn` yet).
  - Anatomist90's full upload list was read from the Commons API tonight. Files worth viewing next (none fetched or viewed yet; check each licence and whether the specimen is fetal): Piriformis_muscle.jpg, Sacral_plexus.JPG, Male_pelvic_cavity.jpg, Seminal_vesicles_and_rectum.JPG, Seminal_vesicles.jpg, Gluteus_maximus.jpg, Gluteus_medius_muscle.jpg, Uterine_artery.jpg, Ureter_and_uterine_artery.JPG, Ureters_and_common_iliac_vessels.jpg, Hypogastric_artery.jpg, Male_hypogastric_artery.jpg, Rectum.jpg, Uterus.jpg, Ovaries.jpg, Pelvis.jpg, Posterior_surface_of_sacrum.jpg, Lumbar_plexus.jpg, Sciatic_nerve.jpg. Spine: Atlas_vertebrae.jpg, Axis_vertebrae.jpg, Cervical_vertebra.jpg, Thoracic_vertebrae.jpg, Lumbar_vertebrae.jpg, Intervertebral_disks.jpg, Vertebral_column.jpg, Dissection_of_spinal_cord.jpg, Spinal_dura_mater_2.jpg. Abdomen: Lobes_of_liver.jpg, Liver_with_portal_vein_dissected.jpg, Pancreas_in_situ.jpg, Stomach.jpg, Lien_2.jpg, Right_kidney.jpg, Inferior_vena_cava.jpg. Chest and neck: Thorax_section_1 to 11.jpg, Heart_and_lungs.jpg, Trachea.jpg, Thyroid_gland.jpg, Larynx.jpg, Brachial_plexus_1 to 4.jpg, Axilla.jpg.
  - Found: Commons was much stricter tonight. upload.wikimedia.org answered "too many requests" (retry after 600 s) to about 30 of 32 tries, even at one request a minute, and the API refused every licence lookup after the first list call. Its error page says to use standard thumbnail sizes, but those are served from thumb.wikimedia.org, which is blocked here. Allowing thumb.wikimedia.org would probably fix the downloads.
- [ ] Spine structures
- [ ] Abdomen and liver structures
- [ ] Then each new case as it arrives

## Tests and questions (agent: Test builder)
- [x] 2026-12-17 (Omar's request, live) Nodal contouring: Contour mode has "Grow 7 mm" and "Trim bone and muscle" for nodal regions on `gyn`; Quiz has a new type "Nodal contours" (14 MCQs, `"set": "nodes"` in mcq.json; after each answer the region and its bordering landmarks are shown).
  - Next: the same for `mpelvis` and `headneck` once their nodal regions are outlined; a guided lesson in the gynae module that walks through draw, grow, trim; add the nodal set to the gynae module test.
- [x] 2026-12-17 Baseline test: 30 scan-based questions across regions, guided, no answers shown until the end, score saved. Built as `site/test.html` + `site/tests.json` (12 tap, 14 name-the-arrow, 4 level or space; female pelvis 6, male pelvis 5, spine 9, head and neck 6, abdomen and thorax 2, PET-CT 2). Reached from "Test" in the top bar and a tile on the home page.
  - Found: there are no test scans (`_t`) yet, so all 30 questions use the teaching scans, on slices or planes the lessons do not open. Move each region's questions to its test scan when it arrives (edit `tools/test_builder/build_baseline.py`, rebuild, re-check every picture, and raise `version`).
  - Found: the test loads seven scans, about 125 MB in all (`lspine` alone is 31.6 MB). Smaller test scans would make it quicker on a phone.
  - Found: thorax, breast and brain have no scan yet, so the baseline has only one chest question (oesophagus, on the PET-CT's CT). Add questions for each new region as its scan arrives, keeping the total at 30.
  - Found: the female pelvis `rectum` outline is the whole colon, so "Tap the rectum" is limited to a few low slices. A separate rectum outline on `gyn` would be better.
  - Not done: module tests are listed on the Test page as "coming soon". The page already handles MCQ-only questions (no scan), so module tests only need their questions added to `tests.json`.
- [x] 2026-12-18 Gynae module test: built. 38 MCQs, 30 spotters and 22 clinical questions (12 new, 1 reworded, 9 of the existing nodal contouring set). Each sitting draws 12 spotters, 12 MCQs and 6 clinical questions; answers to missed written questions are shown at the end. Reached from the Test page and from "Take the module test" on the module page.
  - Found: no `gyn_t` test scan yet, so all 30 spotters use the teaching scan on slices the lessons and baseline do not open. Move them when `gyn_t` arrives (edit `tools/test_builder/build_gynae.py`, rebuild, re-check with `sheet.py`, raise `version`).
  - Found: RCR has no nodal contouring guidance for cervix or endometrium. Its dose fractionation chapter points to the Taylor 2007 atlas and Small 2008; only the RCR vulval cancer recommendations (2024) give nodal borders. Questions therefore cite Small 2021 (NRG Oncology/RTOG), Taylor 2005, RCR vulval 2024 and Gay 2012.
  - Found: five of the older nodal contouring questions could not be checked against a source tonight (the full text of Taylor 2005 and Small 2008 is not open access), so they are left out of the test but still show in Quiz > Nodal contours: trim bone, muscle and bowel; presacral strip 10 mm (Taylor 2005); why artery and vein are outlined together; external iliac to inguinal at the femoral heads; groups always in the cervix volume.
  - Found: the Small 2021 paper and its atlas slides disagree on where the presacral volume starts (aortic bifurcation or iliac bifurcation). No question asks it.
  - Not done: no questions yet on the vaginal cuff and parametrial volume, or on EMBRACE II volumes for intact cervix (Fields 2024 is the NRG update for intact cervix). No uterus, cervix, vagina, ovary, ureter, piriformis or levator ani spotters: `gyn` has no outlines for them.
- [ ] Spine module test
- [ ] PET-CT module test
- [ ] Foundations module test
- [ ] Then each new module as its scan arrives

## Spaces and nodal regions (agent: Spaces and nodes)
- [x] 2026-12-17 Female pelvis (`gyn`): existing nodal regions reviewed; obturator regions redrawn (the old strip sat too low); added inguinal nodal regions, mesorectum, ischioanal fossae and parametria. New "Spaces" layer in the viewer (off under "All types"; choose the Spaces chip). Script: `tools/spaces/build_gyn.py`.
  - Not added: a separate presacral space (it would overlap the presacral nodal region; one voxel can hold one label). The presacral note now says where the space is.
  - Found: the internal iliac regions stop at about S3 (the vessel outlines are short drafts), and there is a 2 cm gap between the lower end of the external iliac regions (top of the femoral heads) and the top of the inguinal regions. Both need longer vessel outlines.
  - Found: `gyn` has no outline for levator ani, piriformis, vagina, anal canal or a separate rectum. With them the mesorectum, ischioanal fossae and parametria could be drawn more closely.
  - Found: the uterus is bulky with large veins beside it, and its outline is a box-like draft. A proper uterus and cervix outline is needed before the parametria can be trusted.
- [x] 2026-12-18 Male pelvis (`mpelvis`): added common, external and internal iliac, obturator, presacral and inguinal nodal regions, the mesorectum and the ischioanal fossae (14 outlines, ids 54 to 67, keys end `_male` so the notes are written for prostate, rectal and anal cancer). Scripts: `tools/spaces/build_mpelvis.py`, `site_mpelvis.py`, `render.py`.
  - Not added: para-aortic region (the scan starts at L3 and the aorta divides at L3/L4, so only 2 cm would show); a separate presacral space (same reason as `gyn`); periprostatic and seminal vesicle fat (too little fat on this slim patient to draw by geometry).
  - Found: still no outline for obturator internus, levator ani, piriformis, the internal iliac veins or the penile bulb. With levator ani the roof of the ischioanal fossa and the floor of the mesorectum could be drawn properly; with the veins and piriformis the internal iliac region could be drawn to its real size.
  - Found: sacral segments are not outlined separately, so "bottom of S3" is an estimate (72 mm along the front of the sacrum from the promontory). The sacrum on this patient is steeply tilted.
  - Next for the Test builder: nodal contour questions and Grow/Trim practice can now use `mpelvis` (keys `nodes_*_male_*`).
- [ ] Head and neck (`headneck`): not outlined yet and needed for the module: brainstem, full parotid glands (the automatic ones are too small), oral cavity, external carotid and vertebral arteries, posterior belly of digastric, brachial plexus, cochleae, nodal levels I to X, parapharyngeal and retropharyngeal spaces
- [ ] Liver in three phases (`liver`): porta hepatis, coeliac axis region, para-aortic and aortocaval regions
- [ ] Thorax (`thorax`): not outlined yet and needed for the module: azygos vein, subclavian and axillary veins, brachial plexus, pectoralis major and minor, mediastinal nodal stations (IASLC), hila, supraclavicular fossae, axillary levels
- [ ] Breast and axilla (`breast`): not outlined yet and needed for the module: axillary and subclavian veins and axillary artery, brachial plexus, coracoid process, top of pectoralis minor, axillary levels I to IV, interpectoral nodes, internal mammary nodal volume, supraclavicular fossa
- [ ] PET-CT (`pet`): mediastinal nodal stations, hila, supraclavicular fossae, axillary levels (if the outlines allow)
- [ ] Each new case as it arrives (male pelvis; head and neck nodal levels and spaces; mediastinal stations; axillary levels and supraclavicular fossa)

## Easier to use (agent: Usability)
- [x] 2026-12-17 Home page with three clear routes: Free style, Modules, Test (one line each), "Carry on where you left off" once a lesson has been opened, search below. The old Tools tiles and module cards are gone from Home; quiz and spotter exam are now under Test > Quick practice, drawing is under More in the viewer.
- [x] 2026-12-17 Top bar the same on every page: Home, Free style, Modules, Test, Sign out (site.js and viewer.html). About is in the footer and under the scan. Inside a module, Modules goes back to that module's page.
- [x] 2026-12-17 Viewer, first pass: Window and Outlines moved under More (windows stay beside the views during lessons, because lessons teach them); on phones the scan title no longer repeats above the Scan menu, More is always on screen, and the quiz question and answers fit on one screen with the scan.
- [x] 2026-12-17 First-visit guide: four tips over the scan the first time Free style opens ("Got it" hides it for good; localStorage `rtv-guide`).
- [ ] Viewer: the four mode buttons (Learn, Explore, Quiz, Contour) still sit above every scan. In Free style show only the scan menu; reach Quiz from Test and Contour from More or its own entry. "Explore" and "Free style" are two words for one thing: settle on one.
- [ ] Viewer: `viewer.html` with no `mode=` opens on the lesson list (old default "learn"). Search results whose key is not found (e.g. `find=bladder`) land there too. Default to explore.
- [ ] Free style opens with a structure already chosen, so the hint reads "Tap it again to clear it" before the user has tapped anything. Open with nothing chosen, or reword.
- [ ] Free style on phones: the structure list, layers and type chips are a long scroll below the scan (page is about 2,800 px). Fold the list behind one "All structures" control.
- [ ] Quiz: five question types in one row (scrolls sideways on phones; "Spotter: type it" is off screen). Cut to three or four plain names.
- [ ] Lesson text says the window and phase buttons are "under the scan"; they are above it. Small wording fix in lessons.json (lessons intro-ct, intro-phases, intro-mri).
- [ ] About page "How to use it" still describes Learn / Explore / Quiz / Contour; rewrite around the three routes.
- [ ] Modules page and module page: check tap sizes and whether "Quiz this module" / "Explore the scans" compete with "Start the module".
- [ ] Test page: no footer (About link) and the result screen's way back; walk the whole 30-question test as a first-time user.

## Later (not scheduled yet; do not start)
- Contouring guidance per tumour site: where the GTV and CTV (including nodal CTV) go, based on RCR and consensus guidelines
- Before/after study features: participant codes, consent, confidence ratings, results page
- [x] 2026-12-17 Admin mode for Omar to check and correct outlines: built (`viewer.html?admin=1`, `tools/admin/apply_corrections.py`). Any agent given a corrections file applies it, re-checks and updates REVIEW.md.
