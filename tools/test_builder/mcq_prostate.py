#!/usr/bin/env python3
"""Adds the prostate module's MCQs (prm..) and clinical questions (prc.., "set": "clinical") to site/mcq.json. Safe to run twice (replaces its own).
Run from the repo root:  python3 tools/test_builder/mcq_prostate.py
Clinical questions: each fact was read in the named source on 2026-12-25 (see REVIEW.md): Hall 2021, Salembier 2018, Gay 2012 (full text), PI-RADS v2.1 2019,
Rasch 1999, McLaughlin 2010 and Roach 2010 (abstracts), RCR dose fractionation fourth edition 2024 (prostate chapter).
Not read tonight: the TNM 8 manual (prc01, prc02 are standard TNM facts)."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'mcq.json')
ZO, AP, SV, OA, NO, CL = 'Prostate zones and capsule', 'Apex, urethra and penile bulb', 'Seminal vesicles', 'Organs at risk and pelvic floor', 'Vessels and nodes', 'Staging and planning (clinical)'
Q = []
def q(key, region, label, stem, opts, a, explain, case, clinical=False):
    n = sum(1 for x in Q if bool(x.get('set')) == clinical) + 1
    o = {'key': key, 'stem': stem, 'opts': opts, 'a': a, 'explain': explain + (' Needs consultant check.' if clinical else ''), 'case': case}
    if clinical: o['set'] = 'clinical'
    o.update(id=('prc%02d' if clinical else 'prm%02d') % n, m='prostate', region=region, label=label); Q.append(o)
MR, CT, MM = 'pmri', 'mpelvis', 'mmri'
q('prostate_pz_mr', ZO, 'Peripheral zone on T2', 'On a T2 MRI of a healthy young prostate, how does the peripheral zone look?',
  ['Dark, with round nodules', 'Black, like bone cortex', 'Bright, at the back and sides', 'Bright, but only along the front', 'The same as muscle'], 2,
  'The peripheral zone is full of fluid-filled glands, so it is bright on T2. It wraps round the back and sides of the gland.', MR)
q('prostate_pz_mr', ZO, 'Largest zone', 'Which part holds most of the glandular tissue in a young man?',
  ['Peripheral zone', 'Transition zone', 'Central zone', 'Anterior fibromuscular stroma', 'Verumontanum'], 0,
  'The peripheral zone has about 70 to 80%, the central zone about 20% and the transition zone about 5%. The anterior stroma has none.', MR)
q('prostate_tz_mr', ZO, 'Benign enlargement', 'Which zone enlarges in benign prostatic hyperplasia?',
  ['Peripheral zone', 'Central zone', 'Anterior stroma', 'Transition zone', 'Seminal colliculus'], 3,
  'The transition zone, on both sides of the urethra, grows with age and forms nodules. It can squeeze the central and peripheral zones thin.', MR)
q('prostate_tz_mr', ZO, 'Central zone', 'A 45-year-old has symmetrical dark tissue on T2 at the prostate base, on both sides of the ejaculatory ducts. What is it most likely to be?',
  ['Bilateral cancer', 'Normal central zone', 'Bladder muscle', 'Blood after biopsy', 'Enlarged transition zone nodules'], 1,
  'The central zone surrounds the ejaculatory ducts at the base. It is normally dark on T2 and ADC, and symmetrical. Asymmetry is what should worry you.', MR)
q('prostate_tz_mr', ZO, 'Anterior stroma', 'Which part of the prostate contains no glandular tissue?',
  ['Apex', 'Central zone', 'Peripheral zone', 'Transition zone', 'Anterior stroma'], 4,
  'The anterior fibromuscular stroma is muscle and fibrous tissue. It is a dark, symmetrical band at the front on T2.', MR)
q('prostate_pz_mr', ZO, 'Prostate capsule', 'Where is the prostate capsule normally incomplete?',
  ['At the back, next to the rectum', 'On the left side only', 'At the apex and in front', 'All round the mid-gland', 'Nowhere: it is a complete layer'], 2,
  'The capsule is an outer band of fibromuscular tissue, not a true capsule. It is missing in front and at the apex, so spread outside the gland is harder to judge there.', MR)
q('prostate_tz_mr', ZO, 'Surgical capsule', 'What is the "surgical capsule" on T2 MRI?',
  ['A dark line between transition and peripheral zones', 'The outer edge of the prostate, next to the fat', 'The layer between the prostate and the rectum', 'The dark wall round each of the seminal vesicles', 'A band of scar left in the gland by a biopsy'], 0,
  'It is compressed tissue between the transition and peripheral zones, seen as a thin dark line. The true outer edge is the prostate capsule.', MR)
q('nvb_region_left', ZO, 'Neurovascular bundles', 'On an axial slice, where are the main neurovascular bundles of the prostate?',
  ['At 12 o\'clock', 'At about 1 and 11 o\'clock', 'At 3 and 9 o\'clock, inside levator ani', 'At about 5 and 7 o\'clock', 'At 6 o\'clock'], 3,
  'They run at the back outer corners, between prostate, rectum and levator ani: 5 o\'clock on the patient\'s left and 7 o\'clock on the right.', MR)
q('nvb_region_right', ZO, 'What the bundles do', 'The nerves in the neurovascular bundles beside the prostate mainly control what?',
  ['Sensation in the thigh', 'Erection', 'Hip adduction', 'Rectal filling', 'Bladder sensation only'], 1,
  'The cavernous nerves run in and around these bundles to the penis. They are the nerves a surgeon tries to spare.', MR)
q('prostate_pz_mr', ZO, 'Reading ADC with high b', 'Which pair of findings is most suspicious for cancer in the peripheral zone?',
  ['Bright on ADC and dark on high b', 'Bright on ADC and bright on high b', 'Dark on ADC and dark on high b', 'Bright on T2 and bright on ADC', 'Dark on ADC and bright on high b'], 4,
  'Packed cells slow the movement of water: dark on the ADC map and bright on the high b value image. Fluid is bright on ADC and fades on high b.', MR)
q('prostate_mmr', AP, 'Base and apex', 'Which statement about the prostate is correct?',
  ['The base points down', 'The base is next to the penile bulb', 'The base lies against the bladder', 'The apex lies against the bladder', 'The apex lies against the seminal vesicles'], 2,
  'The names are upside down from what you might expect: the base is at the top against the bladder, and the apex is at the bottom above the urethral sphincter.', MM)
q('membranous_urethra', AP, 'Below the apex', 'Scrolling down on axial T2, the prostate disappears and a small dark ring is left in the midline. What is it?',
  ['Urethra with its sphincter', 'Penile bulb in its fascia', 'Anal canal with its sphincter', 'Pair of ejaculatory ducts', 'Deep dorsal vein'], 0,
  'The membranous urethra, wrapped in the external urethral sphincter, lies between the apex and the penile bulb.', MM)
q('penile_bulb', AP, 'Penile bulb on T2', 'How does the penile bulb look on axial T2?',
  ['A dark ring in the midline, behind the anal canal', 'A pair of bright tubes, between bladder and rectum', 'A black line on the back of the pubic bones', 'A bright midline oval, in front of the anal canal', 'A dark band on the pelvic side wall'], 3,
  'It is erectile tissue full of slow-moving blood, so it is bright. It lies between the ischiopubic rami, below the pelvic floor.', MM)
q('penile_bulb', AP, 'What the bulb is part of', 'The penile bulb is the back end of which structure?',
  ['Corpus cavernosum', 'Corpus spongiosum', 'Bulbospongiosus muscle', 'External anal sphincter', 'Prostate apex'], 1,
  'The bulb is the widened end of the corpus spongiosum and holds the urethra. The corpora cavernosa end as the crura, on the bone at each side.', MM)
q('membranous_urethra', AP, 'Order from top to bottom', 'What is the correct order from top to bottom?',
  ['Bladder, penile bulb, prostate, membranous urethra', 'Prostate, bladder, membranous urethra, penile bulb', 'Bladder, membranous urethra, prostate, penile bulb', 'Bladder, prostate, penile bulb, membranous urethra', 'Bladder, prostate, membranous urethra, penile bulb'], 4,
  'Bladder neck, prostate, membranous urethra in its sphincter, then the bulb. Counting back up from the bulb is a good way to find the apex.', MM)
q('prostate', AP, 'Why the apex is hard on CT', 'Why is the prostate apex hard to find on CT?',
  ['Bowel gas in the rectum hides it', 'It is full of calcium, which causes streaks', 'It looks the same as the muscles around it', 'It lies below the usual field of view', 'It moves up and down with each breath'], 2,
  'All three are soft tissue of nearly the same grey. T2 MRI separates them, and sagittal and coronal views help.', CT)
q('prostate_mmr', AP, 'Best plane for the ends', 'Which view best helps you judge the top and bottom of the prostate?',
  ['Sagittal', 'Axial only', 'A bone window', 'A chest X-ray', 'The scout image'], 0,
  'On axial slices the base and apex fade in and out. The sagittal shows both ends in one picture, next to the bladder neck and the urethra.', MM)
q('seminal_vesicles_mr', SV, 'Position of the seminal vesicles', 'Where are the seminal vesicles?',
  ['Below the prostate, beside the urethra', 'In front of the prostate, behind the symphysis', 'Inside the prostate, in the transition zone', 'Above the prostate, between bladder and rectum', 'Behind the rectum, in front of the sacrum'], 3,
  'They lie behind the bladder base and in front of the rectum, just above the prostate base.', MR)
q('seminal_vesicles_mr', SV, 'Ejaculatory duct', 'The ejaculatory duct is formed where the seminal vesicle joins which structure?',
  ['Ureter', 'Vas deferens', 'Urethra', 'Epididymis', 'Bladder neck'], 1,
  'The vas deferens joins on the inner side. The duct then runs through the central zone to open at the verumontanum.', MR)
q('seminal_vesicles_mr', SV, 'Normal signal', 'Why are normal seminal vesicles bright on T2?',
  ['They contain fat', 'They contain fresh blood', 'They contain calcium', 'They have fast blood flow', 'They contain fluid'], 4,
  'They are coiled tubes full of fluid. They shrink and darken with age and after hormone treatment or radiotherapy.', MR)
q('rectum_mr', SV, 'Denonvilliers fascia', 'Which layer separates the prostate and seminal vesicles from the rectum?',
  ['Presacral fascia', 'Perineal membrane', 'Denonvilliers fascia', 'Inguinal ligament', 'Peritoneum along its whole length'], 2,
  'Denonvilliers fascia is a thin layer in front of the rectum. Rectal spacers are placed in the plane between prostate and rectum.', MR)
q('levator_ani_right', OA, 'Levator ani or obturator internus', 'Which muscle is the thin band next to the prostate that meets its partner behind the rectum?',
  ['Levator ani', 'Obturator internus', 'Piriformis', 'Gluteus maximus', 'Iliopsoas'], 0,
  'Levator ani forms a V on axial slices. Obturator internus is thicker, lies against the bone and never crosses the midline.', MM)
q('obturator_internus_right', OA, 'Obturator internus', 'Which muscle lines the inner side wall of the pelvis next to the obturator nodes?',
  ['Levator ani', 'Gluteus medius', 'Piriformis', 'Obturator internus', 'Pectineus'], 3,
  'It covers the inner side of the hip bone and obturator foramen, and leaves through the lesser sciatic foramen.', CT)
q('anal_canal', OA, 'Anorectal junction', 'Which muscle makes a sling behind the bowel at the anorectal junction?',
  ['Obturator internus', 'Puborectalis', 'Piriformis', 'Coccygeus', 'External oblique'], 1,
  'Puborectalis, part of levator ani, pulls the junction forwards. This makes the sharp bend seen on a sagittal view.', MM)
q('rectum_male', OA, 'Rectal wall next to the prostate', 'Which part of the rectal wall lies closest to the prostate?',
  ['Back wall', 'Left side wall', 'Right side wall', 'Upper third, front wall', 'Lower third, front wall'], 4,
  'The front wall of the lower rectum touches the back of the prostate, with only Denonvilliers fascia and a little fat between.', CT)
q('urinary_bladder_male', OA, 'Bladder filling', 'What does a comfortably full bladder do in pelvic radiotherapy?',
  ['It pulls the rectum forwards', 'It makes the prostate smaller', 'It pushes small bowel up and away', 'It moves the femoral heads', 'It makes the obturator nodes larger'], 2,
  'A full bladder lifts small bowel out of the pelvis and moves most of the bladder wall away from the target. The filling has to be repeatable.', CT)
q('nodes_obturator_male_right', NO, 'First nodes for prostate cancer', 'Which nodes are among the usual first sites of spread from the prostate?',
  ['Obturator and internal iliac', 'Inguinal and femoral', 'Mesenteric and coeliac', 'Popliteal and inguinal', 'Para-aortic and mediastinal'], 0,
  'The prostate drains mainly to the obturator, internal iliac and external iliac nodes, with some drainage to the presacral nodes.', CT)
q('external_iliac_vein_right', NO, 'External iliac artery and vein', 'At the pelvic brim, where is the external iliac vein compared with its artery?',
  ['In front and lateral', 'Directly in front', 'Lateral', 'Behind and medial', 'On the other side of psoas'], 3,
  'The vein lies behind and medial to the artery, and stays medial as it becomes the femoral vein.', CT)
q('common_iliac_artery_right', NO, 'Common iliac division', 'The common iliac artery divides into external and internal branches in front of which joint?',
  ['Hip joint', 'Sacroiliac joint', 'Pubic symphysis', 'L2/L3 disc', 'Sacrococcygeal joint'], 1,
  'It divides at the pelvic brim, in front of the sacroiliac joint. The internal iliac then turns back and down.', CT)
q('nodes_obturator_male_left', NO, 'Obturator region', 'What borders the obturator nodal region on its outer (lateral) side?',
  ['Bladder', 'Seminal vesicles', 'Rectum', 'Sacrum', 'Obturator internus'], 4,
  'The strip of fat lies on the inner side of obturator internus, with the bladder medially and the external iliac vein in front.', CT)
# clinical
q('seminal_vesicles_mr', CL, 'T3a and T3b', 'A prostate cancer grows into the right seminal vesicle. There is no spread to other organs next to the prostate. What is the T stage (TNM 8, 2017)?',
  ['T2c', 'T3a', 'T3b', 'T4', 'T1c'], 2, 'In TNM 8 (UICC, 2017) spread outside the capsule is T3a and spread into a seminal vesicle is T3b.', MR, True)
q('levator_ani_left', CL, 'T4 disease', 'MRI shows prostate cancer growing into levator ani. What is the T stage (TNM 8, 2017)?',
  ['T4', 'T3b', 'T3a', 'T2', 'N1'], 0, 'In TNM 8 (UICC, 2017) a tumour that is fixed or invades the external sphincter, rectum, bladder, levator ani or pelvic wall is T4.', MM, True)
q('prostate_pz_mr', CL, 'Lead sequence in the peripheral zone', 'In PI-RADS v2.1 (2019), which sequence leads the score for a lesion in the peripheral zone?',
  ['T1', 'T2', 'Contrast-enhanced T1', 'Diffusion (DWI)', 'STIR'], 3, 'PI-RADS v2.1 (2019): diffusion leads in the peripheral zone and T2 leads in the transition zone.', MR, True)
q('prostate', CL, 'CT against MRI volume', 'You outline the prostate on CT and then on MRI. According to Rasch (1999), how do the volumes usually compare?',
  ['CT is about half the MRI volume', 'CT is about 1.4 times the MRI volume', 'They are the same', 'CT is about 3 times the MRI volume', 'CT is smaller, but only at the apex and base'], 1,
  'Rasch and colleagues (1999) found CT volumes about 1.4 times larger than axial MRI volumes. The extra was mostly at the apex and at the base of the seminal vesicles.', CT, True)
q('membranous_urethra', CL, 'Structures left out of the prostate', 'On planning MRI for localised prostate cancer, which structure does the ESTRO ACROP guideline (2018) leave out of the prostate outline?',
  ['Peripheral zone at the apex', 'Transition zone', 'Central zone', 'Anterior stroma', 'External urethral sphincter'], 4,
  'The ESTRO ACROP guideline (Salembier 2018) leaves out the external sphincter. The bright peripheral zone at the apex helps to tell the two apart.', MM, True)
q('penile_bulb', CL, 'Penile bulb outline', 'How does the RTOG pelvic atlas (Gay 2012) define the penile bulb as an organ at risk?',
  ['All the erectile tissue, including the shaft', 'Both crura, where they lie against the bone', 'The bulb below the urogenital diaphragm, not the shaft', 'The membranous urethra with the external sphincter', 'All soft tissue between the two ischial tuberosities'], 2,
  'The RTOG atlas (Gay 2012) takes the bulb just below the genitourinary diaphragm and does not follow it forwards into the shaft. It is best seen on T2 MRI.', MM, True)
q('penile_bulb', CL, 'Penile bulb dose', 'What does QUANTEC (Roach 2010) suggest for the penile bulb?',
  ['Keep the mean dose to 95% of it below 50 Gy', 'Keep the maximum dose to any part below 10 Gy', 'Keep the mean dose to the whole bulb below 5 Gy', 'Accept any dose, as it has no known effect', 'Give up target coverage to keep it below 20 Gy'], 0,
  'QUANTEC (Roach 2010) suggests a mean dose to 95% of the bulb below 50 Gy, without giving up target coverage. The bulb may only stand in for nearby structures that matter for erection.', MM, True)
q('rectum_male', CL, 'Lower limit of the rectum', 'In the RTOG male pelvis atlas (Gay 2012), where does the rectum outline start at its lower end?',
  ['Top of the femoral heads', 'Bottom of the third sacral segment', 'Lower border of the prostate outline', 'Lowest level of the ischial tuberosities', 'Upper border of the pubic symphysis'], 3,
  'The RTOG atlas (Gay 2012) starts the rectum at the lowest level of the ischial tuberosities and stops where the bowel loses its round shape and joins the sigmoid. The anorectum outline starts at the anal verge.', CT, True)
q('nodes_common_iliac_male_right', CL, 'Top of the nodal volume', 'Where does the NRG Oncology atlas (Hall 2021) start the elective pelvic nodal volume for prostate cancer at its upper end?',
  ['Renal veins (usually L1/L2)', 'Aortic bifurcation (usually L4/L5)', 'Sacral promontory (usually L5/S1)', 'Top of the femoral heads', 'Bottom of the sacroiliac joints'], 1,
  'The NRG atlas (Hall 2021) starts at the aortic bifurcation or the start of the inferior vena cava, whichever is higher: usually about L4/L5. Older atlases started lower.', CT, True)
q('nodes_presacral_male', CL, 'Bottom of the presacral region', 'In the NRG Oncology atlas (Hall 2021), how far down is the presacral region followed for prostate cancer?',
  ['L5', 'Bottom of S1', 'Tip of the coccyx', 'Anorectal junction', 'Bottom of S3'], 4,
  'The NRG atlas (Hall 2021) includes the presacral nodes down to the bottom of S3. Rectal cancer volumes run lower.', CT, True)
q('nodes_obturator_male_right', CL, 'Lower end of the obturator region', 'Where does the obturator region end in the NRG Oncology atlas (Hall 2021) for an intact prostate?',
  ['At the penile bulb', 'At the anal verge', 'Where the seminal vesicles meet the prostate', 'At the lesser trochanter', 'At the bottom of the ischial tuberosities'], 2,
  'The NRG atlas (Hall 2021) tapers the obturator region from the top of the seminal vesicles and ends it where they join the prostate.', CT, True)
q('prostate', CL, 'UK schedule for localised disease', 'Which schedule does the RCR (dose fractionation, fourth edition, 2024) recommend for prostate-only radiotherapy over 4 weeks?',
  ['60 Gy in 20 fractions', '40 Gy in 15 fractions', '30 Gy in 10 fractions', '50 Gy in 25 fractions', '20 Gy in 5 fractions'], 0,
  'The RCR (fourth edition, 2024) recommends 60 Gy in 20 fractions over 4 weeks, the schedule tested in CHHiP. It also lists 36.25 Gy in 5 fractions for stereotactic treatment.', CT, True)
M = [x for x in json.load(open(P)) if not str(x.get('id', '')).startswith(('prm', 'prc'))] + Q
json.dump(M, open(P, 'w'), indent=0, ensure_ascii=False)
from collections import Counter
print(len(Q), Counter(x['a'] for x in Q), 'longest-option keys:', sum(1 for x in Q if len(x['opts'][x['a']]) == max(map(len, x['opts']))))
