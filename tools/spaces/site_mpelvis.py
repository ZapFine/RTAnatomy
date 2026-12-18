#!/usr/bin/env python3
"""Teaching text for the male pelvis nodal regions and spaces: notes, landmarks, search entries and the 'outlines' wording.
Run from the repo root after build_mpelvis.py --write:  python3 tools/spaces/site_mpelvis.py"""
import json, os, re
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site')
def rw(name, fn):
    p = os.path.join(SITE, name); raw = open(p).read(); d = json.loads(raw)
    style = None
    for kw in (dict(indent=0, ensure_ascii=True), dict(indent=0, ensure_ascii=False), dict(ensure_ascii=False), dict(ensure_ascii=True), dict(indent=1, ensure_ascii=False), dict(indent=1, ensure_ascii=True)):
        if json.dumps(d, **kw) == raw.rstrip('\n'): style = kw; break
    assert style is not None, name + ': could not match the file format'
    fn(d); open(p, 'w').write(json.dumps(d, **style) + ('\n' if raw.endswith('\n') else ''))
NOTES = {
 'nodes_common_iliac_male': {
  'what': 'The common iliac lymph node region.',
  'identify': 'Find the aortic bifurcation (here at L3/L4, higher than usual) and follow each common iliac artery and vein down to where they divide in front of the sacroiliac joint. The nodes lie in the fat around the vessels: in front, at the sides, and behind between the vessels, psoas and the spine.',
  'confuse': 'Unopacified bowel loops, the ureter crossing in front at the bifurcation, the gonadal vessels on psoas, and the left common iliac vein crossing behind the right artery.',
  'relations': 'Psoas laterally, L4 to S1 behind, small bowel and sigmoid mesentery in front. The sympathetic trunk and the lumbosacral trunk lie behind.',
  'rt': 'The next step up from the pelvic nodes. For prostate nodal radiotherapy the NRG Oncology atlas (Hall 2021) starts at the aortic bifurcation, about L4/L5; the older RTOG atlas (Lawton 2009) started at L5/S1 and the UK PIVOTAL atlas (Harris 2015) at the lower border of L5. Rectal and anal volumes usually start lower, near the common iliac bifurcation (Valentini 2016; RCR anal guidance 2024). Drawn here as the fat within 7 mm of the vessels: a teaching guide, not a contour.'},
 'nodes_external_iliac_male': {
  'what': 'The external iliac lymph node region.',
  'identify': 'Follow the external iliac artery and vein from the common iliac bifurcation along the pelvic brim, on the medial edge of iliopsoas, to the inguinal ligament. The vein lies behind and medial to the artery. The nodes lie in the fat around both, mostly medial and in front.',
  'confuse': 'The vas deferens and the inferior epigastric and deep circumflex iliac vessels near the groin; bowel loops and a full bladder medially.',
  'relations': 'Iliopsoas laterally, the obturator region behind and below, bladder and bowel medially. Below the inguinal ligament the vessels become femoral and the nodes become inguinal.',
  'rt': 'Drains the prostate, bladder and the inguinal nodes. Included in prostate and bladder pelvic nodal volumes and in anal cancer; in rectal cancer usually only when the tumour reaches anterior organs (Valentini 2016). Where the region ends differs: the top of the femoral heads (Lawton 2009; Harris 2015) or the inguinal ligament (Hall 2021). Here it is drawn to the inguinal ligament as the fat within 7 mm of the vessels: a teaching guide, not a contour.'},
 'nodes_internal_iliac_male': {
  'what': 'The internal iliac (hypogastric) lymph node region.',
  'identify': 'From the common iliac bifurcation follow the internal iliac artery back and down into the pelvis, towards the greater sciatic notch. It soon divides into branches on the pelvic side wall. The nodes lie in the fat around the trunk and its branches, in front of the sacroiliac joint and then in front of piriformis.',
  'confuse': 'The sacral nerve roots and lumbosacral trunk on piriformis, the ureter crossing in front, and the vessels themselves when they are not opacified. The veins are large and lie behind and medial to the artery.',
  'relations': 'Sacroiliac joint and piriformis behind, the obturator region in front, mesorectum medially lower down. Branches leave through the greater sciatic foramen (gluteal, pudendal) and the obturator canal.',
  'rt': 'A main route of spread from the prostate, bladder, the rectum below the peritoneal reflection and the anal canal. In every prostate nodal volume and in rectal and anal volumes. The back limit is the front of piriformis (Hall 2021); for rectal cancer the region is followed down to the pelvic floor (Valentini 2016). On this scan only the artery is outlined, as a short draft; the region is the fat within 7 mm of the artery and the branches that could be followed by brightness, and it stops at about the top of the femoral heads. The veins are not outlined, so the region is too small behind: a teaching guide, not a contour.'},
 'nodes_obturator_male': {
  'what': 'The obturator lymph node region.',
  'identify': 'Look at the inner side wall of the pelvis at the level of the hip joint. Obturator internus lines the bone. The strip of fat on its inner surface, behind the external iliac vein and in front of the internal iliac branches, holds the obturator nerve, vessels and nodes. Follow it down to the obturator canal, at the top of the obturator foramen under the superior pubic ramus.',
  'confuse': 'The obturator nerve and vessels running through the strip, the vas deferens and ureter medially, and the bladder wall. A full bladder presses the strip thin.',
  'relations': 'Obturator internus laterally; bladder and, lower down, the seminal vesicles and mesorectum medially; external iliac vein in front and above; levator ani arises from the fascia of obturator internus below.',
  'rt': 'Often the first nodes involved by prostate and bladder cancer. Prostate atlases draw a strip about 1 to 2 cm wide along the side wall joining the external and internal iliac volumes (Hall 2021; 18 mm in Harris 2015), ending at the top of the pubic symphysis (Lawton 2009) or 1 cm above it (Harris 2015). For rectal cancer the obturator nodes are added for cT4 tumours, heavy nodal disease or involved internal iliac nodes (Valentini 2016). RCR anal guidance (2024) uses the name only for the lower part, from just above the obturator canal. Drawn here as the fat within 18 mm of the side wall, from about the top of obturator internus to just above the obturator canal: a teaching guide, not a contour.'},
 'nodes_presacral_male': {
  'what': 'The presacral lymph node region, in the fat in front of the upper sacrum.',
  'identify': 'Find the sacral promontory on a sagittal view, then the front (pelvic) surface of S1 to S3 below it. The region is a band of fat about 1 cm thick on that surface, between the sacral foramina. On this patient the sacrum is steeply tilted, so on axial slices the band looks like a broad block in front of S1 and S2.',
  'confuse': 'The mesorectum, which lies in front and below, inside the mesorectal fascia; the median and lateral sacral vessels; the sacral nerve roots at the foramina; the common iliac veins at the promontory.',
  'relations': 'Sacrum behind; mesorectum and rectosigmoid in front; internal iliac regions and the sacroiliac joints at the sides.',
  'rt': 'Included in prostate nodal volumes as a strip about 10 to 12 mm thick in front of S1 to S3 (Lawton 2009; Harris 2015; Hall 2021), leaving out the foramina. Always included in rectal cancer, where it runs down to the lower end of the mesorectum (Valentini 2016), and in anal cancer (RCR anal guidance 2024). Drawn here as the fat within 10 mm of the front of the sacrum, between the foramina; the lower end at S3 is an estimate from the length of the sacrum. A teaching guide, not a contour.'},
 'nodes_inguinal_male': {
  'what': 'The inguinal lymph node region in the femoral triangle: superficial nodes in the fat under the skin of the groin, and deep nodes beside the femoral vein.',
  'identify': 'Find the femoral artery and vein as they come out under the inguinal ligament, in front of the femoral head. Lateral to medial: nerve, artery, vein. The nodes lie in the fat in front of and medial to the vessels, around the top of the great saphenous vein, between sartorius laterally and adductor longus and pectineus medially.',
  'confuse': 'The spermatic cord, which lies medial and is not part of the region; the great saphenous vein and its branches; a femoral or inguinal hernia.',
  'relations': 'Inguinal ligament above, sartorius laterally, adductor longus medially, iliopsoas and pectineus behind, skin and fascia in front.',
  'rt': 'First nodes for the anal canal below the dentate line, the anal margin, the penis, the scrotal skin and the skin of the leg. Always in anal cancer volumes; in rectal cancer only when the tumour reaches the anal canal or external sphincter (Valentini 2016). The prostate does not drain here, and the testis drains to the para-aortic nodes. The lower limit differs between guidelines: the level of the lesser trochanter (RCR anal guidance 2024), the saphenofemoral junction (Valentini 2016) or 2 cm below it (Myerson 2009). Drawn here as the fat up to 2 cm in front of and 1.5 cm medial to the femoral vessels, down to the lower edge of the ischial tuberosities: a teaching guide, not a contour.'},
 'space_mesorectum_male': {
  'what': 'The mesorectum: the fat that wraps the rectum, with the superior rectal vessels, lymphatics and mesorectal nodes, enclosed by the mesorectal fascia.',
  'identify': 'Find the rectum in front of the sacrum and coccyx. The mesorectum is the fat around it: thickest behind and at the sides, thin in front, where the seminal vesicles and prostate lie close. It tapers away below, where levator ani meets the rectal wall, and ends above where the sigmoid leaves the sacrum. The mesorectal fascia is a fine line on MRI and is usually not seen on CT.',
  'confuse': 'The presacral space behind the fascia; the ischioanal fossa below and outside levator ani; the obturator and internal iliac fat on the side wall, outside the fascia.',
  'relations': 'Sacrum, coccyx and presacral space behind; levator ani and the pelvic side wall at the sides; seminal vesicles, prostate and bladder in front, separated by the rectoprostatic (Denonvilliers) fascia.',
  'rt': 'The first site of nodal spread from rectal cancer, and the plane of total mesorectal excision. The distance from tumour to the mesorectal fascia on MRI guides treatment before surgery. The whole mesorectum is in every rectal volume (Valentini 2016); for anal cancer RCR guidance (2024) includes the lower 50 mm when it is not involved. In prostate radiotherapy the front of the mesorectum and rectum is the dose-limiting neighbour. Drawn here as the fat that can be reached from the rectal wall within about 2 cm without crossing muscle: a teaching guide, not a contour.'},
 'space_ischioanal_male': {
  'what': 'The ischioanal (ischiorectal) fossa: a wedge of fat on each side of the anal canal, below the pelvic floor.',
  'identify': 'On axial slices below the prostate, find the anal canal in the midline. The dark triangle of fat on each side is the fossa. Its lateral wall is obturator internus and the ischial tuberosity; its medial wall and sloping roof are the external sphincter and levator ani; gluteus maximus closes it behind. On a coronal view levator ani is the thin line running from the side wall down to the anal canal: fat below it is ischioanal, fat above it is pelvic.',
  'confuse': 'The mesorectum, which is above levator ani; the fat under the skin of the buttock, which joins the fossa below; the pudendal vessels and nerve in the pudendal canal on the lateral wall.',
  'relations': 'Levator ani and external sphincter medially; obturator internus, its fascia and the ischial tuberosity laterally; gluteus maximus and the sacrotuberous ligament behind; skin below. The two fossae join behind the anal canal.',
  'rt': 'A route for direct spread of low rectal and anal cancers, and where perianal abscesses and fistulae track. It is not included routinely: it is added when tumour invades the external sphincter or the fossa itself (Valentini 2016; RCR anal guidance 2024). Drawn here as the fat between the outlined and unoutlined muscles from the anal verge upwards; the roof is cut off flat about 1.5 cm above the anal canal outline because levator ani is not outlined. A teaching guide, not a contour.'},
}
LM = {
 'femoral_artery': 'Femoral vessels: the inguinal nodes lie in the fat in front of and medial to them, from the inguinal ligament down to about the lesser trochanter (RCR anal guidance 2024).',
 'anal_canal': 'External sphincter: medial wall of the ischioanal fossa. The anal verge is the lower limit of the fossa and of anal cancer volumes (RCR anal guidance 2024).',
 'rectum_male': 'The mesorectum surrounds the rectum. It ends above where the sigmoid leaves the sacrum, and below where levator ani meets the rectal wall (the lower limit used by Valentini 2016).',
 'seminal_vesicles': 'Front of the mesorectum: the seminal vesicles and prostate lie directly in front of the rectum, behind the bladder.',
}
OUTL_OLD = 'Obturator internus, levator ani, piriformis, the penile bulb, nodal regions and the mesorectum are not outlined yet.'
OUTL_NEW = ('The nodal regions and spaces are drawn by geometry as a teaching guide, not as contours, and need a consultant check: the fat within 7 mm of the common and external iliac vessels and of the internal iliac artery and the branches that could be followed; '
            'the fat on the pelvic side wall behind the external iliac vein for the obturator nodes; about 1 cm in front of the upper sacrum for the presacral nodes (the lower end at S3 is estimated); the fat in front of and medial to the femoral vessels for the inguinal nodes; '
            'the fat around the rectum for the mesorectum; and the fat beside the anal canal for the ischioanal fossae. The Spaces layer is off until you choose it. Obturator internus, levator ani, piriformis, the internal iliac veins and the penile bulb are not outlined yet.')
def notes(d):
    for k, v in NOTES.items(): d[k] = v
def lm(d):
    for k, v in LM.items(): d[k] = v
def cases(d):
    for c in d:
        if c['id'] == 'mpelvis': c['outlines'] = c['outlines'].replace(OUTL_OLD, OUTL_NEW); assert OUTL_NEW in c['outlines']
def search(d):
    labels = json.load(open(os.path.join(SITE, 'mpelvis_labels.json')))
    d['s'] = [e for e in d['s'] if not (e[2] == 'mpelvis' and re.match(r'nodes_|space_', e[1]))]
    last = max(i for i, e in enumerate(d['s']) if e[2] == 'mpelvis')
    d['s'][last + 1:last + 1] = [[l['name'], l['key'], 'mpelvis'] for l in labels if re.match(r'nodes_|space_', l['key'])]
rw('notes.json', notes); rw('landmarks.json', lm); rw('cases.json', cases); rw('search.json', search)
p = os.path.join(SITE, 'viewer.html'); h = open(p).read()
if OUTL_OLD in h: h = h.replace(OUTL_OLD, OUTL_NEW); open(p, 'w').write(h)
assert OUTL_NEW in open(p).read()
print('done')
