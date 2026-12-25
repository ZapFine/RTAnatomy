#!/usr/bin/env python3
"""Prostate module: case rows, viewer entries, search, notes, landmarks, lessons and the module entry. Safe to run twice.
Run from the repo root:  python3 tools/scan_scout/mmri/site_prostate.py"""
import json, re
S = 'site/'
load = lambda f: json.load(open(S + f))
# ---------- cases ----------
SUB = 'Apex, penile bulb, pelvic floor · 1.5 T T2'
CREDIT = ("Scan: Cancer Moonshot Biobank prostate cancer collection (CMB-PCA, patient MSB-08309), a man with prostate cancer (age not given) having a pelvic MRI at 1.5 T; "
 "The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0; National Cancer Institute Cancer Moonshot Biobank. Three T2 scans from one visit: axial (0.43 mm pixels, 5 mm slices), sagittal (0.39 mm pixels, 3 mm slices) and coronal (0.43 mm pixels, 5 mm slices). "
 "They are shown on one 0.7 mm grid, so each is sharp in its own plane and soft in the other two: pick the scan that matches the view. Brightness was evened out by us. "
 "The field runs from the penile bulb to the top of the bladder. The prostate and seminal vesicles are small and dark throughout, so this is not the scan for learning the zones: use the Prostate MRI. This is not a radiology report.")
OUTL = ("The prostate, penile bulb, membranous urethra with its sphincter, seminal vesicles, bladder, rectum, anal canal, levator ani and obturator internus were drawn by us on key axial slices, joined between slices and trimmed by signal. These are drafts. "
 "The neurovascular bundle region is the triangle of fat and small vessels between prostate, rectum and levator ani, not the nerves themselves. The penile bulb is cut off flat in front, where it becomes the shaft. The change from anal canal to rectum is a flat cut at the anorectal junction. "
 "The pubic symphysis is drawn by geometry. The bones, gluteus maximus and iliopsoas were outlined automatically (TotalSegmentator MRI). The perineal membrane, dorsal venous complex, zones of the prostate and nodal regions are not outlined. Teaching approximations: not checked by a radiologist.")
c = load('cases.json'); ids = [x['id'] for x in c]
row = dict(id='mmri', title='Male pelvis MRI', sub=SUB, credit=CREDIT, outlines=OUTL)
if 'mmri' in ids: c[ids.index('mmri')] = row
else: c.insert(ids.index('pmri') + 1, row)
EDIT = {
 'mpelvis': [('Obturator internus, levator ani, piriformis, the internal iliac veins and the penile bulb are not outlined yet.',
   'Obturator internus was drawn by us on key slices and trimmed by density: a draft. Levator ani, piriformis, the internal iliac veins and the penile bulb are not outlined: on this CT they cannot be told apart clearly enough from what lies beside them (see the Male pelvis MRI for the bulb and levator ani).')],
 'pmri': [('Obturator internus, levator ani, the neurovascular bundles, the urethra and the mesorectal fascia are not outlined yet.',
   'Levator ani, obturator internus and the membranous urethra with its sphincter were drawn by us on key slices and trimmed by signal; the neurovascular bundle region is the triangle of fat and small vessels between prostate, rectum and levator ani, not the nerves themselves; the pubic symphysis is drawn by geometry. All are drafts. The urethra inside the prostate and the mesorectal fascia are not outlined.')]}
v = open(S + 'viewer.html').read(); q = lambda s: s.replace('\\', '\\\\').replace("'", "\\'")
for cid, subs in EDIT.items():
    r = next(x for x in c if x['id'] == cid)
    for a, b in subs:
        if a in r['outlines']: r['outlines'] = r['outlines'].replace(a, b)
        if q(a) in v: v = v.replace(q(a), q(b))
        assert b in r['outlines'] and q(b) in v, cid
open(S + 'cases.json', 'w').write(json.dumps(c, indent=0))
ent = ("    { id: 'mmri', title: 'Male pelvis MRI', sub: '%s', start: 'prostate_mmr', phaseNames: ['Axial T2', 'Sagittal T2', 'Coronal T2'], phase: 0,\n      credit: '%s',\n      outlines: '%s' },\n") % (q(SUB), q(CREDIT), q(OUTL))
if "{ id: 'mmri'," in v: v = re.sub(r"    \{ id: 'mmri',.*?\n.*?\n.*?\},\n", lambda m: ent, v, count=1)
else: k = v.index("    { id: 'gmri', title"); v = v[:k] + ent + v[k:]
open(S + 'viewer.html', 'w').write(v)
# body figure: the pelvis scans sit low on the figure
for cid, fig in (('pmri', [84, 95]), ('mmri', [82, 99])):
    k = load(cid + '_case.json'); k['fig'] = fig; json.dump(k, open(S + cid + '_case.json', 'w'))
s = load('search.json'); s['t']['mmri'] = 'Male pelvis MRI'
for cid in ('mpelvis', 'pmri', 'mmri'):
    have = {(x[1], x[2]) for x in s['s']}; new = [[l['name'], l['key'], cid] for l in load(cid + '_labels.json') if (l['key'], cid) not in have]
    at = max([i for i, x in enumerate(s['s']) if x[2] == cid] or [len(s['s']) - 1]) + 1; s['s'][at:at] = new
open(S + 'search.json', 'w').write(json.dumps(s))
# ---------- notes ----------
N = {
'penile_bulb': dict(what='The bulb of the penis: the swollen back end of the corpus spongiosum, the erectile tissue around the urethra. The urethra enters it just below the pelvic floor.',
 identify='In the midline between the two ischiopubic rami, just below the perineal membrane and in front of the anal canal. On T2 it is bright and oval, with a thin dark edge. On a sagittal view it is the rounded end of the shaft, tucked under the prostate.',
 confuse='The crura of the penis lie on either side, against the bone: do not include them. Do not follow the bulb forwards into the shaft. On CT it can hardly be told from the muscle around it: use MRI.',
 relations='Membranous urethra and perineal membrane above; perineal body and anal canal behind; crura and ischiopubic rami at the sides; prostate apex 1 to 2 cm above.',
 rt='Outlined as an organ at risk in prostate radiotherapy. The RTOG pelvic atlas (Gay 2012) takes the part just below the genitourinary diaphragm and leaves out the shaft. Higher dose is linked with erectile problems, though the bulb may only stand in for nearby nerves and vessels (QUANTEC, Roach 2010). It is also the starting point for finding the apex: count up from it.'),
'membranous_urethra': dict(what='The short part of the urethra between the prostate apex and the penile bulb, with the external urethral sphincter wrapped round it (one outline, draft).',
 identify='Below the apex the gland disappears and a small round target is left in the midline: a dark ring of sphincter muscle round a slightly brighter centre. It is about 1 to 2 cm long.',
 confuse='The apex, which is wider and has bright peripheral zone at its sides on T2. On CT the two look the same, and the ring is easily drawn as prostate.',
 relations='Prostate apex above; penile bulb below; front edges of levator ani (puborectalis) at both sides; dorsal venous complex and lower edge of the symphysis in front; anorectal junction and perineal body behind.',
 rt='It marks the lower limit of the prostate, so it must be found before the apex can be. The ESTRO ACROP guideline (Salembier 2018) leaves the external sphincter out of the prostate. Dose to the urethra matters most in stereotactic and brachytherapy plans.'),
'levator_ani': dict(what='Levator ani: the thin sheet of muscle that forms most of the pelvic floor (puborectalis, pubococcygeus and iliococcygeus). Each side is a draft outline.',
 identify='On T2 a thin dark band on each side that runs from the back of the pubis, past the prostate, to meet behind the rectum: a V on axial slices and a funnel on coronal slices. Bright ischioanal fat lies outside it.',
 confuse='Obturator internus, which is thicker, lies further out against the bone and does not cross the midline. On CT levator ani blends with the apex of the prostate and the rectal wall, and is easily included in either.',
 relations='Prostate, neurovascular bundles and rectum on its inner side; ischioanal fossa and obturator internus on its outer side; puborectalis slings round the anorectal junction.',
 rt='It narrows to a slit or hourglass at the bottom of the prostate, which is a guide to the apex on CT (RTOG atlas, Gay 2012). The ESTRO ACROP guideline (Salembier 2018) leaves it out of the prostate unless T4 disease is suspected: spread into levator ani is stage T4. In low rectal cancer, whether it is involved decides if the sphincter can be kept.'),
'nvb_region': dict(what='The region of the neurovascular bundle: a triangle of fat holding small vessels and the cavernous nerves for erection (draft; the nerves cannot be seen one by one).',
 identify='At the back outer corner of the prostate, at about 5 o\'clock on the patient\'s left and 7 o\'clock on the right, between prostate, rectum and levator ani. On T2 it is bright fat with small dots and lines in it.',
 confuse='The nerves spread wider than this triangle in many men, over the side of the gland. Bright veins beside the prostate are part of the venous plexus and not a sign of disease.',
 relations='Prostate capsule in front and medially; rectum behind; levator ani on the outer side. The angle between prostate and rectum here is the rectoprostatic angle.',
 rt='Loss of the fat in this angle, or left and right bundles that look different, suggest spread through the capsule (PI-RADS v2.1, 2019), which is stage T3a. It is not a routine organ at risk outline; some teams spare it in trials of stereotactic treatment.'),
'prostate_mmr': dict(what='The prostate (whole gland, draft outline). On this scan it is small and dark throughout, as can happen after hormone treatment, so the zones cannot be seen.',
 identify='Below the bladder and above the pelvic floor, with the symphysis in front and the rectum behind. Start on the sagittal view: base against the bladder, apex pointing down and forwards to the membranous urethra.',
 confuse='At the base, the bladder neck muscle. At the apex, levator ani at the sides and the sphincter below. In front, the bright dorsal venous complex.',
 relations='Bladder neck above; seminal vesicles above and behind; rectum behind, across Denonvilliers fascia; levator ani at the sides; symphysis and retropubic fat in front.',
 rt='The whole gland is the usual target. The apex is where observers differ most, even on MRI (ESTRO ACROP, Salembier 2018), so check it on sagittal and coronal views.'),
'seminal_vesicles_mmr': dict(what='The seminal vesicles (draft outline). Here they are small and grey, without the bright fluid seen in the Prostate MRI patient.',
 identify='Two ovals behind the bladder and above the prostate base, with the vasa deferentia as small rings on their inner sides.',
 confuse='Do not expect them always to be bright: they shrink and darken with age and after hormone treatment or radiotherapy. That alone does not mean tumour. Bright dots at the sides are veins.',
 relations='Bladder in front; Denonvilliers fascia and rectum behind; prostate base below; vasa deferentia medially.',
 rt='Tumour in them is stage T3b. For planning, the inner part nearest the prostate is often included with the target according to risk (ESTRO ACROP, Salembier 2018).'),
'urinary_bladder_mmr': dict(what='The bladder (draft outline of the outer wall).',
 identify='Urine is very bright on T2 with a dark muscular wall. The wall is thick here because the bladder is fairly empty.',
 confuse='At the bladder neck the dark wall runs into the front of the prostate base: use the sagittal view to separate them.',
 relations='Symphysis and retropubic fat in front; prostate below; seminal vesicles and rectum behind; bowel on top.',
 rt='Organ at risk. Outline the outer wall, from base to dome. Filling changes its size and shape, so planning and treatment follow the same drinking protocol.'),
'rectum_mmr': dict(what='The rectum, from the anorectal junction to the top of the scan (draft outline).',
 identify='A dark-walled tube in bright mesorectal fat behind the prostate, with black gas inside in places. It bends sharply backwards at the anorectal junction.',
 confuse='Do not include levator ani, which joins its outer wall at the anorectal junction, or the mesorectal fat.',
 relations='Prostate and seminal vesicles in front; sacrum and coccyx behind; levator ani at the sides low down; anal canal below.',
 rt='The main organ at risk in prostate radiotherapy: its front wall touches the back of the prostate. Gas or faeces pushes the prostate forwards, so an empty rectum is wanted for planning.'),
'anal_canal_mmr': dict(what='The anal canal with its sphincters (draft outline), about 4 cm long, from the anorectal junction to the anal verge.',
 identify='A round, layered tube below the pelvic floor: grey internal sphincter inside, a thin bright layer, then the dark external sphincter. Bright ischioanal fat lies on both sides.',
 confuse='At the top, puborectalis wraps round the back and blends with the external sphincter. In front, the perineal body and penile bulb are separate.',
 relations='Penile bulb and perineal body in front; ischioanal fossae at the sides; levator ani above; anococcygeal ligament behind.',
 rt='An organ at risk in prostate radiotherapy. Some guidelines outline it with the rectum as one anorectum, down to the anal verge (RTOG atlas, Gay 2012). It is the target in anal cancer.'),
}
P = dict(what='The gland around the first part of the urethra, just below the bladder neck. Base above, apex below.',
 identify='On CT, a rounded piece of soft tissue behind the symphysis, between bladder and rectum. The zones cannot be seen: MRI is needed. A sagittal view helps with both ends.',
 confuse='At the apex, levator ani and the urethral sphincter look the same as prostate on CT. At the base, the bladder wall and seminal vesicles blend with it. In front, the venous plexus is easily included. CT outlines come out about 1.4 times larger than MRI ones (Rasch 1999).',
 relations='Rectum behind (felt on rectal examination); symphysis and retropubic fat in front; levator ani at the sides; seminal vesicles above and behind; penile bulb 1 to 2 cm below the apex.',
 rt='The target in prostate cancer. Planning CT is fused with T2 MRI to find the edges. Rectum, bladder, femoral heads, penile bulb and bowel are the main organs at risk.')
n = load('notes.json')
for k, x in N.items(): n[k] = x
n['prostate'] = {**n['prostate'], **P}
if not n['pubic_symphysis'].get('confuse'): n['pubic_symphysis']['confuse'] = 'The bone is the two pubic bodies; the joint is only the narrow gap between them (dark on T2, grey on CT).'
n['pubic_symphysis']['relations'] = 'Bladder and retropubic space behind it; the dorsal venous complex, prostate and membranous urethra behind its lower part in men.'
open(S + 'notes.json', 'w').write(json.dumps(n, indent=0, ensure_ascii=False))
lm = load('landmarks.json')
lm.update({'penile_bulb': 'Start at the penile bulb and count upwards to find the prostate apex: bulb, then membranous urethra, then apex.',
 'membranous_urethra': 'Lower limit of the prostate: below the apex only the round urethra and sphincter are left, between the edges of levator ani.',
 'levator_ani': 'Side border of the apex. It closes to a slit or hourglass at the bottom of the prostate (RTOG atlas, Gay 2012).',
 'nvb_region': 'Back outer corner of the prostate at about 5 and 7 o\'clock; the rectoprostatic angle.',
 'prostate': 'The base lies against the bladder neck; the apex lies near the lower edge of the symphysis, but the level varies between men.',
 'seminal_vesicles': 'The obturator nodal region tapers from the top of the seminal vesicles and ends where they join the prostate (Hall 2021).'})
open(S + 'landmarks.json', 'w').write(json.dumps(lm, indent=0))
# ---------- lessons ----------
G = 'Prostate and male pelvis'
def st(h, view, key, text, show, notes=(), task=None, **k):
    d = dict(h=h, view=view, at={'key': key}, **k); d['show'] = show; d['text'] = text
    if notes: d['notes'] = [dict(arrow=a, text=t) for a, t in notes]
    if task: d['task'] = dict(tap=task[0], ask=task[1], ok=task[2], **({'no': task[3]} if len(task) > 3 else {}))
    return d
PZ, TZ = 'prostate_pz_mr', 'prostate_tz_mr'; NB = ['nvb_region_right', 'nvb_region_left']; LV = ['levator_ani_right', 'levator_ani_left']; OI = ['obturator_internus_right', 'obturator_internus_left']
LES = [
 dict(id='pro-zones', group=G, title='Prostate zones and capsule on T2', mins=6, case='pmri', intro='The zones on T2 MRI, the capsule, the neurovascular bundles, and what diffusion adds.', steps=[
  st('Where you are', 'sag', TZ, 'A 3 T prostate MRI, cut through the **midline**. **Bladder** (bright urine) above, **prostate** below it, **rectum** behind. T2 is the scan for anatomy: fluid is bright, muscle is dark. The field is small on purpose, to give fine detail.', [PZ, TZ, 'urinary_bladder_mr', 'rectum_mr', 'pubic_symphysis'],
     [('urinary_bladder_mr', 'Bladder'), (TZ, 'Prostate'), ('rectum_mr', 'Rectum'), ('pubic_symphysis', 'Symphysis')], phase=0, win='soft'),
  st('Peripheral zone', 'ax', PZ, 'The **peripheral zone** is the **bright** crescent at the back and sides. It holds about **70 to 80%** of the gland tissue in a young man, and most cancers start here. A dark patch in it is suspicious, but inflammation and bleeding after a biopsy can look the same.', [PZ, 'rectum_mr'],
     [(PZ, 'Peripheral zone'), ('rectum_mr', 'Rectum')], (PZ, 'Tap the peripheral zone.', 'Yes: the bright crescent, right against the rectum.', 'Look for the brighter tissue at the back and sides.'), atz=46),
  st('Transition zone, central zone and stroma', 'ax', TZ, 'The **transition zone** wraps round the urethra. It is only about 5% of the gland in a young man, but it is the part that **enlarges with age**, with rounded nodules. The **central zone** surrounds the ejaculatory ducts at the base and is normally dark and **symmetrical**. The **anterior stroma** is a dark band at the front with no gland tissue. All three share one draft outline here.', [PZ, TZ],
     [(TZ, 'Transition zone'), (PZ, 'Peripheral zone')], (TZ, 'Tap the transition zone.', 'Correct: darker and patchy, in the middle and front.', 'It is the darker part in the middle and front of the gland.'), atz=52),
  st('Capsule and neurovascular bundles', 'ax', NB[0], 'The **capsule** is a thin dark line round the peripheral zone. It is a band of fibromuscular tissue, and it is **missing at the apex and in front**. The **neurovascular bundles** run at the back outer corners, at about **5 and 7 o\'clock**, in the fat between prostate, rectum and levator ani. Loss of that fat, a bulge or an irregular edge suggests spread outside the gland (**T3a**).', [PZ, TZ] + NB + LV,
     [(NB[0], 'Bundle region, right'), (LV[1], 'Levator ani'), (PZ, 'Peripheral zone')], (NB[1], 'Tap the left neurovascular bundle region.', 'Yes: the triangle at the back outer corner.', 'It is the small fatty triangle between prostate, rectum and levator ani.'), atz=52),
  st('Compare the two sides lower down', 'ax', PZ, 'Now nearer the apex. The left peripheral zone is bright; the **right is darker**. A radiologist marked a biopsy target in the right peripheral zone towards the apex. T2 alone cannot say what it is, so look at diffusion next.', [PZ, 'rectum_mr'], [('rectum_mr', 'Rectum')], phase=0, atz=30),
  st('ADC', 'ax', PZ, 'The **ADC map**: tissue where water moves less is **dark**. The right side of the gland is darker than the left. The picture is blocky because diffusion scans have low resolution: use it to find disease, not to draw edges.', [PZ], phase=1, atz=30),
  st('High b value', 'ax', PZ, 'The **high b value** image (b 1400): restricted tissue stays **bright**, and here the right side is brighter. Dark on ADC **and** bright on high b is the suspicious pair. In PI-RADS v2.1 (2019) **diffusion leads in the peripheral zone** and **T2 leads in the transition zone**.', [PZ], phase=2, atz=30),
 ]),
 dict(id='pro-levels', group=G, title='Base, mid-gland, apex and penile bulb on MRI', mins=7, case='mmri', intro='Read the prostate from top to bottom, then find the apex by counting up from the penile bulb.', steps=[
  st('Side view first', 'sag', 'prostate_mmr', 'Start on the **sagittal**. The **base** (upper third) sits against the bladder. The **apex** (lower third) points down and forwards. Below it come the **membranous urethra** and then the bright **penile bulb**. This gland is small and dark throughout, so look at shape here and not at zones.', ['prostate_mmr', 'membranous_urethra', 'penile_bulb', 'urinary_bladder_mmr', 'rectum_mmr', 'pubic_symphysis'],
     [('urinary_bladder_mmr', 'Bladder'), ('prostate_mmr', 'Prostate'), ('membranous_urethra', 'Membranous urethra'), ('penile_bulb', 'Penile bulb'), ('rectum_mmr', 'Rectum')], phase=1, win='soft'),
  st('Base', 'ax', 'prostate_mmr', 'The **base**. The dark ring in front is **bladder neck** muscle, and it runs into the gland with no clear line. The bundles and veins lie at the back corners. Use the sagittal view to decide where bladder ends and prostate starts.', ['prostate_mmr', 'rectum_mmr'] + NB,
     [('prostate_mmr', 'Prostate base'), ('rectum_mmr', 'Rectum')], phase=0, atz=95),
  st('Mid-gland', 'ax', 'prostate_mmr', 'The **mid-gland** is the widest part and the easiest to outline. The bright dot is the **urethra**, near the verumontanum. **Levator ani** is a thin dark band on each side, and **obturator internus** is the thick muscle outside it, against the bone.', ['prostate_mmr', 'rectum_mmr'] + LV + OI,
     [('prostate_mmr', 'Mid-gland'), (LV[0], 'Levator ani'), (OI[1], 'Obturator internus')], (LV[1], 'Tap the left levator ani.', 'Yes: the thin band beside the gland.', 'It is the thin dark band. The thick muscle against the bone is obturator internus.'), phase=0, atz=74),
  st('Start again from below: the penile bulb', 'ax', 'penile_bulb', 'To find the apex, come up **from below**. The **penile bulb** is the bright oval in the midline between the ischiopubic rami, in front of the anal canal. It is easy on T2.', ['penile_bulb', 'anal_canal_mmr', 'hip_right', 'hip_left'],
     [('penile_bulb', 'Penile bulb'), ('anal_canal_mmr', 'Anal canal')], ('penile_bulb', 'Tap the penile bulb.', 'Correct.', 'Bright, oval and in the midline, in front of the anal canal.'), phase=0, atz=22),
  st('Membranous urethra', 'ax', 'membranous_urethra', 'Higher up, the bulb is gone. A small round **target** is left: the **membranous urethra** inside the dark ring of the external sphincter, with levator ani (puborectalis) beside it. There is **no prostate at this level**.', ['membranous_urethra', 'anal_canal_mmr'] + LV,
     [('membranous_urethra', 'Urethra and sphincter'), ('anal_canal_mmr', 'Anal canal')], ('membranous_urethra', 'Tap the membranous urethra.', 'Yes: a small ring in the midline.', 'Look in the midline behind the symphysis, in front of the anal canal.'), phase=0, atz=52),
  st('Apex', 'ax', 'prostate_mmr', 'A few millimetres higher, tissue appears on both sides of the ring: this is the **apex**. Observers disagree here more than anywhere else, even with MRI (ESTRO ACROP, Salembier 2018).', ['prostate_mmr', 'anal_canal_mmr'] + LV,
     [('prostate_mmr', 'Apex'), ('anal_canal_mmr', 'Anal canal')], phase=0, atz=60),
  st('Check on the coronal', 'cor', 'prostate_mmr', 'The **coronal** shows the stack in one picture: bladder, prostate, urethra, bulb. The two sides of levator ani slope in like a **funnel**, and the apex sits in the bottom of it. Check every apex on sagittal and coronal views.', ['prostate_mmr', 'membranous_urethra', 'penile_bulb', 'urinary_bladder_mmr'] + LV + OI,
     [('prostate_mmr', 'Prostate'), ('penile_bulb', 'Penile bulb'), (OI[0], 'Obturator internus')], phase=2),
 ]),
 dict(id='pro-apex-ct', group=G, title='The same levels on CT: apex and base', mins=5, case='mpelvis', intro='Why CT makes the prostate look bigger, and how to judge its two ends.', steps=[
  st('What CT shows', 'sag', 'prostate', 'The same anatomy on CT. Bladder, prostate, sphincter and pelvic floor are all **nearly the same grey**. In one study with both scans, the CT prostate was on average **1.4 times larger** than the MRI one, with most of the difference at the **apex** and the **base** (Rasch 1999). This is why T2 MRI is fused for planning.', ['prostate', 'urinary_bladder_male', 'seminal_vesicles', 'rectum_male', 'anal_canal', 'pubic_symphysis'],
     [('urinary_bladder_male', 'Bladder'), ('prostate', 'Prostate'), ('rectum_male', 'Rectum'), ('pubic_symphysis', 'Symphysis')], win='soft'),
  st('Below the prostate', 'ax', 'anal_canal', 'Level of the **penile bulb**: the midline tissue between the two bony rami, in front of the anal canal. On this CT the bulb cannot be separated from the crura and muscle beside it, so it is **not outlined**. Compare it with the bright oval on the MRI in the last lesson.', ['anal_canal', 'ischial_tuberosity_right', 'ischial_tuberosity_left'],
     [('anal_canal', 'Anal canal'), ('ischial_tuberosity_right', 'Ischial tuberosity')], atz=22),
  st('The doubtful zone', 'ax', 'prostate', 'Near the bottom of the automatic prostate outline. Prostate, sphincter and levator ani make **one grey shape**, and no one can choose the exact apex slice from this picture alone. Two aids on CT: the levator ani closes to a **slit or hourglass** just below the apex (RTOG atlas, Gay 2012), and the outline should look like a **smooth globe** from the side (McLaughlin 2010). Better: use the MRI.', ['prostate', 'anal_canal'] + OI,
     [('prostate', 'Lowest part of the outline'), ('anal_canal', 'Anal canal'), (OI[1], 'Obturator internus')], atz=45),
  st('Mid-gland', 'ax', 'prostate', 'The mid-gland is clearer. Fat separates it from **obturator internus** on each side. Behind, the **front wall of the rectum** touches it. The dark fat in front is the retropubic space.', ['prostate', 'rectum_male', 'pubic_symphysis'] + OI,
     [('prostate', 'Prostate'), ('rectum_male', 'Rectum'), (OI[0], 'Obturator internus')], ('prostate', 'Tap the prostate.', 'Correct.', 'It lies between the symphysis and the rectum.'), atz=58),
  st('Base', 'ax', 'prostate', 'At the **base** the bladder is in front and the prostate behind, with very little between them. Urine is a shade darker than gland (about 0 to 20 HU). Bladder contrast or the MRI settles it.', ['prostate', 'urinary_bladder_male', 'rectum_male'],
     [('urinary_bladder_male', 'Bladder'), ('prostate', 'Prostate base'), ('rectum_male', 'Rectum')], ('urinary_bladder_male', 'Tap the bladder.', 'Yes: in front, and slightly darker.', 'The bladder is in front, just behind the pubic bones.'), atz=68),
 ]),
 dict(id='pro-sv', group=G, title='Seminal vesicles and their relations', mins=4, case='pmri', intro='Find the seminal vesicles, what lies around them, and why they matter in staging.', steps=[
  st('Bright tubes behind the bladder', 'ax', 'seminal_vesicles_mr', 'The **seminal vesicles** are clusters of bright, fluid-filled tubes behind the **bladder** and in front of the **rectum**, just above the prostate base.', ['seminal_vesicles_mr', 'urinary_bladder_mr', 'rectum_mr'],
     [('seminal_vesicles_mr', 'Seminal vesicles'), ('urinary_bladder_mr', 'Bladder'), ('rectum_mr', 'Rectum')], ('seminal_vesicles_mr', 'Tap a seminal vesicle.', 'Correct.', 'Look for small bright tubes between the bladder and the rectum.'), phase=0, win='soft', atz=84),
  st('Follow them down', 'ax', 'seminal_vesicles_mr', 'Lower down they move to the **midline**. Each joins the **vas deferens** on its inner side to form an **ejaculatory duct**, which enters the central zone at the base. Tumour can climb this way from the prostate into the vesicles.', ['seminal_vesicles_mr', 'rectum_mr', 'urinary_bladder_mr'], [('seminal_vesicles_mr', 'Near the prostate base')], phase=0, atz=74),
  st('Side view', 'sag', 'seminal_vesicles_mr', 'On the sagittal they sit on the back of the prostate base like a cap, between bladder and rectum. **Denonvilliers fascia**, a thin layer too fine to outline here, separates them from the rectum.', ['seminal_vesicles_mr', PZ, TZ, 'urinary_bladder_mr', 'rectum_mr'],
     [('seminal_vesicles_mr', 'Seminal vesicle'), ('urinary_bladder_mr', 'Bladder'), ('rectum_mr', 'Rectum')], phase=0),
  st('Why they matter', 'ax', 'seminal_vesicles_mr', 'Tumour in a seminal vesicle is stage **T3b**. On MRI look for **dark solid tissue** in the bright tubes, or loss of the angle with the prostate. They are not always bright: they shrink and darken with age and after hormone treatment. Because risk of spread is highest near the prostate, guidelines relate the **length** of vesicle treated to the risk group (ESTRO ACROP, Salembier 2018).', ['seminal_vesicles_mr'], [('seminal_vesicles_mr', 'Seminal vesicles')], phase=0, atz=88),
 ]),
 dict(id='pro-oar', group=G, title='Organs at risk around the prostate', mins=6, case='mpelvis', intro='Rectum, anal canal, bladder, femoral heads, bowel and penile bulb: where each starts and stops.', steps=[
  st('Rectum', 'ax', 'rectum_male', 'The **rectum** lies directly behind the prostate and seminal vesicles, and its **front wall** gets the most dose. Gas or faeces push the prostate forwards, which is why an empty rectum is wanted for planning and treatment.', ['rectum_male', 'prostate', 'urinary_bladder_male', 'seminal_vesicles'],
     [('rectum_male', 'Rectum'), ('prostate', 'Prostate'), ('urinary_bladder_male', 'Bladder')], ('rectum_male', 'Tap the rectum.', 'Correct: just behind the prostate.', 'It holds gas and lies in front of the coccyx.'), win='soft', atz=68),
  st('Where the rectum starts and stops', 'sag', 'rectum_male', 'Guidelines use different lower limits. The RTOG atlas (Gay 2012) starts the **rectum** at the lowest level of the ischial tuberosities, or the **anorectum** at the anal verge. Both stop where the bowel loses its round shape and turns forwards into the **sigmoid**. Know which one your department uses, because dose limits depend on it.', ['rectum_male', 'anal_canal', 'colon_sigmoid', 'sacrum', 'prostate'],
     [('rectum_male', 'Rectum'), ('anal_canal', 'Anal canal'), ('prostate', 'Prostate'), ('sacrum', 'Sacrum')]),
  st('Bladder and bladder neck', 'sag', 'urinary_bladder_male', 'The **bladder** sits on the prostate base. Its neck funnels into the prostatic urethra, so this part is always close to the target. A comfortably full bladder lifts the dome and pushes **bowel** up and away. Outline the outer wall.', ['urinary_bladder_male', 'prostate', 'pubic_symphysis', 'small_bowel_male', 'colon_sigmoid'],
     [('urinary_bladder_male', 'Bladder'), ('prostate', 'Prostate'), ('pubic_symphysis', 'Symphysis')], ('urinary_bladder_male', 'Tap the bladder.', 'Yes.', 'It sits above the prostate, behind the symphysis.')),
  st('Femoral heads', 'ax', 'femoral_head_right', 'The **femoral heads** sit at the level of the bladder and seminal vesicles, in line with beams from the side. The RTOG atlas (Gay 2012) outlines the whole **upper femur**, from the top of the ball to the lowest level of the ischial tuberosities. The outline here is the ball only.', ['femoral_head_right', 'femoral_head_left', 'urinary_bladder_male', 'rectum_male'],
     [('femoral_head_right', 'Right femoral head'), ('urinary_bladder_male', 'Bladder')], ('femoral_head_left', 'Tap the left femoral head.', 'Correct.', "The patient's left is on the right of the screen."), atz=76),
  st('Bowel', 'cor', 'small_bowel_male', '**Small bowel** and **sigmoid** lie above the bladder. In prostate-only treatment they are usually well away. When the **pelvic nodes** are treated they matter much more: look for loops that drop low beside the bladder.', ['small_bowel_male', 'colon_sigmoid', 'urinary_bladder_male'],
     [('small_bowel_male', 'Small bowel'), ('colon_sigmoid', 'Sigmoid')]),
  st('Penile bulb and anal canal', 'ax', 'anal_canal', 'Below the prostate. The **anal canal** is the round tube with ischioanal fat on both sides. The **penile bulb** is in the midline in front of it, but CT shows it poorly: outline it on the T2 MRI. A plan that stretches the target too low, past the true apex, raises the dose to both.', ['anal_canal', 'space_ischioanal_male_right', 'space_ischioanal_male_left'],
     [('anal_canal', 'Anal canal'), ('space_ischioanal_male_left', 'Ischioanal fossa')], ('anal_canal', 'Tap the anal canal.', 'Correct.', 'It is the round soft tissue between the two dark fatty spaces.'), atz=34),
 ]),
 dict(id='pro-nodes', group=G, title='Pelvic vessels and nodal regions', mins=8, case='mpelvis', intro='Follow the vessels down from the aorta and place each nodal region that drains the prostate.', steps=[
  st('The whole chain', 'cor', 'nodes_external_iliac_male_right', 'Nodes lie in the fat **along the vessels**, so the regions are built round the vessels. The prostate drains mainly to the **obturator, internal iliac and external iliac** nodes, and then up to the **common iliac**; some drainage goes back to the **presacral** nodes. These outlines are a teaching guide, not contours.', ['nodes_common_iliac_male_right', 'nodes_common_iliac_male_left', 'nodes_external_iliac_male_right', 'nodes_external_iliac_male_left', 'nodes_internal_iliac_male_right', 'nodes_internal_iliac_male_left', 'nodes_obturator_male_right', 'nodes_obturator_male_left', 'nodes_presacral_male'], win='soft'),
  st('Common iliac', 'ax', 'nodes_common_iliac_male_right', 'The **common iliac** vessels run from the aortic bifurcation, usually **L4 to L5**, to the front of the sacroiliac joint. The bifurcation is higher than usual on this patient (L3/L4): go by the vessels, not the bone. The NRG atlas (Hall 2021) starts the prostate nodal volume at the bifurcation.', ['nodes_common_iliac_male_right', 'nodes_common_iliac_male_left', 'common_iliac_artery_right', 'common_iliac_artery_left', 'common_iliac_vein_right', 'common_iliac_vein_left', 'iliopsoas_right', 'iliopsoas_left'],
     [('common_iliac_artery_right', 'Artery (bright)'), ('common_iliac_vein_left', 'Vein (darker)'), ('iliopsoas_left', 'Psoas')], ('nodes_common_iliac_male_left', 'Tap the left common iliac nodal region.', 'Correct.', "The patient's left is on the right of the screen."), atz=196),
  st('External iliac', 'ax', 'nodes_external_iliac_male_right', 'The **external iliac** artery and vein run along the inner edge of **iliopsoas**. The **vein lies behind and medial** to the artery. The region ends where the vessels leave the pelvis under the inguinal ligament, usually at about the level of the femoral head.', ['nodes_external_iliac_male_right', 'nodes_external_iliac_male_left', 'external_iliac_artery_right', 'external_iliac_vein_right', 'external_iliac_artery_left', 'external_iliac_vein_left', 'iliopsoas_right', 'iliopsoas_left'],
     [('external_iliac_artery_right', 'Artery'), ('external_iliac_vein_right', 'Vein'), ('iliopsoas_right', 'Iliopsoas')], ('external_iliac_vein_left', 'Tap the left external iliac vein.', 'Yes: behind and medial to the artery.', 'It is the darker of the two vessels, behind the bright artery.'), atz=118),
  st('Internal iliac', 'ax', 'nodes_internal_iliac_male_left', 'The **internal iliac** vessels run **back and down** towards the greater sciatic notch. The back limit of the region is the front of **piriformis** (Hall 2021). The outlined artery is short and the veins are not outlined, so this region is drawn too small here.', ['nodes_internal_iliac_male_right', 'nodes_internal_iliac_male_left', 'internal_iliac_artery_right', 'internal_iliac_artery_left', 'sacrum'],
     [('internal_iliac_artery_left', 'Internal iliac artery'), ('nodes_internal_iliac_male_left', 'Internal iliac region')], atz=134),
  st('Obturator', 'ax', 'nodes_obturator_male_right', 'The **obturator** region is the strip of fat on the inner side of **obturator internus**, behind the external iliac vein, with the bladder on its inner side. The obturator nerve and vessels run in it. It tapers below the top of the seminal vesicles and ends about where they join the prostate (Hall 2021).', ['nodes_obturator_male_right', 'nodes_obturator_male_left', 'urinary_bladder_male', 'external_iliac_vein_right', 'external_iliac_vein_left'] + OI,
     [('nodes_obturator_male_right', 'Obturator region'), (OI[1], 'Obturator internus'), ('urinary_bladder_male', 'Bladder')], ('nodes_obturator_male_left', 'Tap the left obturator nodal region.', 'Correct: the strip of side wall fat.', 'It is the fat between the bladder and the side wall.'), atz=86),
  st('Presacral', 'sag', 'nodes_presacral_male', 'The **presacral** region is a band of fat in front of the sacrum, followed down to the bottom of **S3** in the NRG atlas (Hall 2021). The **mesorectum** is in front of it. Mesorectal nodes are not a routine part of the prostate volume.', ['nodes_presacral_male', 'sacrum', 'rectum_male', 'space_mesorectum_male'],
     [('nodes_presacral_male', 'Presacral region'), ('sacrum', 'Sacrum'), ('rectum_male', 'Rectum')]),
  st('Not a prostate group: inguinal', 'ax', 'nodes_inguinal_male_right', 'Below the inguinal ligament the vessels are **femoral** and the nodes are **inguinal**, in the femoral triangle. Vein medial, artery lateral. They drain the skin of the perineum, the penis and the lower anal canal. The prostate does not normally drain here.', ['nodes_inguinal_male_right', 'nodes_inguinal_male_left', 'femoral_artery_right', 'femoral_vein_right', 'femoral_artery_left', 'femoral_vein_left'],
     [('femoral_artery_right', 'Femoral artery'), ('femoral_vein_right', 'Femoral vein')], ('femoral_vein_left', 'Tap the left femoral vein.', 'Correct: medial to the artery.', 'The vein is the darker vessel, nearer the midline.'), atz=66),
 ]),
 dict(id='tour-prostate', group=G, title='Name these: prostate and male pelvis', mins=5, case='mpelvis', intro='Viva-style: an arrow points at a structure, you name it and its relations.',
  tour=['prostate', 'seminal_vesicles', 'urinary_bladder_male', 'rectum_male', 'anal_canal', 'obturator_internus_right', 'pubic_symphysis', 'femoral_head_left', 'ischial_tuberosity_right', 'common_iliac_artery_right', 'common_iliac_vein_left', 'external_iliac_artery_left', 'external_iliac_vein_right', 'internal_iliac_artery_left', 'femoral_vein_right', 'iliopsoas_left', 'nodes_obturator_male_right', 'nodes_presacral_male', 'space_ischioanal_male_left', 'colon_sigmoid', 'small_bowel_male', 'sacrum']),
]
L = load('lessons.json'); new = {l['id'] for l in LES}; L = [l for l in L if l['id'] not in new]
i = max(i for i, l in enumerate(L) if l['id'] == 'tour-gyn') + 1; L[i:i] = LES
raw = open(S + 'lessons.json').read(); open(S + 'lessons.json', 'w').write(json.dumps(L, indent=0, ensure_ascii='\\u' in raw))
# ---------- module ----------
m = open(S + 'modules.json').read().split('\n')
k = next(i for i, x in enumerate(m) if '"id":"prostate"' in x); comma = m[k].rstrip().endswith(',')
E = dict(id='prostate', title='Prostate and male pelvis', tag='Tumour site', colour='#60a5fa', blurb='Prostate zones on MRI, base to apex on MRI and CT, seminal vesicles, organs at risk, and the pelvic vessels and nodal regions.',
 outcomes=['Name the prostate zones and capsule on T2 MRI', 'Find the apex by counting up from the penile bulb', 'Describe the seminal vesicles and their relations', 'Identify the organs at risk for prostate radiotherapy', 'Follow the iliac vessels and place the pelvic nodal regions'],
 lessons=[l['id'] for l in LES], cases=['mpelvis', 'pmri', 'mmri'])
m[k] = ' ' + json.dumps(E, ensure_ascii=False, separators=(',', ':')) + (',' if comma else ''); open(S + 'modules.json', 'w').write('\n'.join(m))
print('ok', sum(len(l.get('steps', [])) for l in LES), 'steps')
