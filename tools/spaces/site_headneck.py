#!/usr/bin/env python3
"""Teaching text for the head and neck nodal levels: notes, landmarks, search entries and the 'outlines' wording.
Run from the repo root after build_headneck.py --write:  python3 tools/spaces/site_headneck.py"""
import json, os, re
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site')
def rw(name, fn):
    p = os.path.join(SITE, name); raw = open(p).read(); d = json.loads(raw)
    style = None
    for kw in (dict(indent=0, ensure_ascii=True), dict(indent=0, ensure_ascii=False), dict(ensure_ascii=False), dict(ensure_ascii=True), dict(indent=1, ensure_ascii=False), dict(indent=1, ensure_ascii=True)):
        if json.dumps(d, **kw) == raw.rstrip('\n'): style = kw; break
    assert style is not None, name + ': could not match the file format'
    fn(d); open(p, 'w').write(json.dumps(d, **style) + ('\n' if raw.endswith('\n') else ''))
G = 'Grégoire 2014'
NOTES = {
 'nodes_level1b': {
  'what': 'Level Ib: the submandibular lymph nodes, in the space that holds the submandibular gland.',
  'identify': 'Find the submandibular gland under the body of the mandible. Level Ib is the space around it: inside the mandible, lateral to the anterior belly of digastric, and in front of the back edge of the gland. It runs from the top of the gland (mylohyoid further forward) down to the lower edge of the hyoid or of the gland, whichever is lower. The nodes lie in the fat in front of and lateral to the gland, beside the facial vein and artery, never inside the gland.',
  'confuse': 'The gland itself; the facial vein and artery crossing it; the sublingual space, which is above mylohyoid; level Ia, between the two anterior bellies of digastric; level II, behind the back edge of the gland.',
  'relations': 'Mandible and platysma laterally; mylohyoid and hyoglossus medially; anterior belly of digastric medially and below; level II behind.',
  'rt': 'Receives lymph from the oral cavity, the front of the nasal cavity, the soft tissues of the mid-face and the submandibular gland, and from level Ia (' + G + '). So it matters most for oral cavity cancers. The gland sits inside the level, so sparing the gland and covering Ib pull against each other. Drawn here as the fat around the gland only: this patient is slim and the band is thin. A teaching guide, not a contour.'},
 'nodes_level2': {
  'what': 'Level II: the upper jugular lymph nodes, around the upper third of the internal jugular vein. It includes the jugulodigastric node.',
  'identify': 'Scroll from the lower edge of the transverse process of C1 down to the lower edge of the body of the hyoid. On each slice find sternocleidomastoid, the internal jugular vein and the internal carotid artery. Level II is the space deep to sternocleidomastoid around the vein: in front it reaches the back edge of the submandibular gland (higher up, the posterior belly of digastric); behind it stops at the back edge of sternocleidomastoid; medially it stops at the medial edge of the internal carotid and the scalene muscles. A line at the back edge of the jugular vein splits it into IIa (in front, round the vessels) and IIb (behind).',
  'confuse': 'The tail of the parotid gland above and lateral; the submandibular gland in front; the external carotid branches and the facial and retromandibular veins, which run through the level; the posterior belly of digastric; level VIIb (retrostyloid nodes), which continues the same space above C1 to the skull base; level V, behind sternocleidomastoid.',
  'relations': 'Sternocleidomastoid, platysma and the parotid laterally; internal carotid, levator scapulae and the scalenes medially; the spinal accessory nerve crosses the level.',
  'rt': 'The commonest site of nodal spread in head and neck cancer. It receives lymph from the nasal cavity, oral cavity, nasopharynx, oropharynx, hypopharynx, larynx and the major salivary glands; IIb is linked most with oropharyngeal and nasopharyngeal primaries (' + G + '). Its upper end lies beside the parotid, which is why covering high level II costs parotid dose. Drawn here as everything without an outline in the space deep to sternocleidomastoid around the carotid and jugular vein, between two flat planes (C1 transverse process and hyoid): a teaching guide, not a contour.'},
 'nodes_level3': {
  'what': 'Level III: the middle jugular lymph nodes, around the middle third of the internal jugular vein.',
  'identify': 'Scroll from the lower edge of the body of the hyoid down to the lower edge of the cricoid cartilage. The level is the space deep to sternocleidomastoid around the jugular vein and common carotid artery: between the front and back edges of sternocleidomastoid, and lateral to the medial edge of the common carotid and the scalene muscles.',
  'confuse': 'The vessels themselves when poorly opacified; the anterior jugular and external jugular veins, which are superficial; omohyoid crossing the vein; the thyroid lobe medially; level V behind the back edge of sternocleidomastoid.',
  'relations': 'Sternocleidomastoid laterally and in front; common carotid, thyroid lobe and the strap muscles medially; scalenes and the phrenic nerve behind.',
  'rt': 'Receives lymph from levels II and V and directly from the oral cavity, nasopharynx, oropharynx, hypopharynx and larynx (' + G + '). Drawn here as everything without an outline in the space deep to sternocleidomastoid around the carotid and jugular vein, between two flat planes (hyoid and cricoid): a teaching guide, not a contour.'},
 'nodes_level4': {
  'what': 'Level IVa: the lower jugular lymph nodes, around the lower third of the internal jugular vein.',
  'identify': 'Start at the lower edge of the cricoid cartilage and scroll down to 2 cm above the top of the manubrium. The level lies deep to sternocleidomastoid around the jugular vein, lateral to the medial edge of the common carotid and the edge of the thyroid, with the scalene muscles behind. Below it, down to the top of the manubrium, is level IVb (the medial supraclavicular nodes), which is not drawn on this scan.',
  'confuse': 'The thyroid lobe; the subclavian vessels and the thoracic duct (left) at the root of the neck; the anterior scalene muscle with the phrenic nerve on it; level Vc lateral to it.',
  'relations': 'Sternocleidomastoid in front and laterally; common carotid and thyroid medially; anterior scalene behind; level III above and level IVb below.',
  'rt': 'Receives lymph from levels III and V and directly from the hypopharynx, larynx, thyroid and cervical oesophagus (' + G + '). The 2013 consensus moved the lower end of the neck levels down to the manubrium by adding IVb, because disease low in the neck was being missed. Drawn here as the space deep to sternocleidomastoid from the cricoid to 2 cm above the manubrium. It is small on this scan, more so on the right, where streaks from dense contrast in the veins spoil the picture: a teaching guide, not a contour.'},
 'nodes_level5': {
  'what': 'Level V: the lymph nodes of the posterior triangle, along the spinal accessory nerve and the transverse cervical vessels. Va is above the lower edge of the cricoid, Vb below it.',
  'identify': 'Find the back edge of sternocleidomastoid and the front edge of trapezius. Level V is the fat between them, under the skin and platysma, lying on levator scapulae above and the scalene muscles below. It starts at the upper edge of the body of the hyoid and runs down to just below the transverse cervical vessels. Below that, down to 2 cm above the manubrium, is level Vc (the lateral supraclavicular nodes), which is not drawn on this scan.',
  'confuse': 'Level IIb and level III, which are deep to sternocleidomastoid, in front of its back edge; the fat deep to trapezius at the back of the neck, which is not level V; the external jugular vein; the brachial plexus coming out between the anterior and middle scalenes.',
  'relations': 'Sternocleidomastoid in front; trapezius behind; skin and platysma laterally; levator scapulae and the scalenes medially (the floor of the triangle).',
  'rt': 'Receives lymph from the occipital and retroauricular nodes, the skin of the back of the scalp and neck, the nasopharynx, the oropharynx and the thyroid (' + G + '). Involved most often in nasopharyngeal cancer. Drawn here as the fat between the two muscles. The transverse cervical vessels could not be traced, so the lower end is set about 1 cm above the clavicles, and this patient is slim with raised shoulders, so the band is thin and differs between the sides: the least certain of the levels on this scan. A teaching guide, not a contour.'},
 'nodes_level7a': {
  'what': 'Level VIIa: the retropharyngeal lymph nodes. The consensus level covers the lateral group (the nodes of Rouvière). They lie in the retropharyngeal space, the thin layer of fat between the pharynx and the prevertebral muscles.',
  'identify': 'On axial slices from the top of C1 (about the level of the hard palate) down to the upper edge of the hyoid, find the pharyngeal constrictor behind the airway and longus capitis and longus colli on the front of the spine. The level is the small block between them on each side: medial to the internal carotid artery, and lateral to a line along the lateral edge of longus capitis. A normal node here is small and often not seen.',
  'confuse': 'The internal carotid artery, which can loop medially behind the pharynx; the sympathetic trunk and superior cervical ganglion on longus capitis; the parapharyngeal fat, which is further forward and lateral; level VIIb (retrostyloid nodes), lateral to the medial edge of the internal carotid.',
  'relations': 'Pharyngeal constrictors in front; longus capitis and longus colli behind; internal carotid artery and the carotid space laterally.',
  'rt': 'Receives lymph from the nasopharynx, the back wall of the pharynx and the oropharynx, mainly the tonsillar fossa and soft palate (' + G + '). These nodes cannot be felt and are not removed in a standard neck dissection, so imaging is the only way to find them. Drawn here as a block about 5 mm deep on the front of the lateral part of the prevertebral muscles, medial to the internal carotid. It is wider and thicker than the true fat plane, and the top is in the part of the scan spoiled by dental streaks: a teaching guide, not a contour.'},
}
LM = {
 'vertebrae_C1': 'Lower edge of the transverse process of C1: top of nodal level II. Above it the same space is level VIIb, the retrostyloid nodes (' + G + ').',
 'hyoid': 'Lower edge of the body of the hyoid: level II above, level III below. Its upper edge is the top of level V and the lower end of the retropharyngeal nodes, level VIIa (' + G + ').',
 'cricoid_cartilage': 'Lower edge of the cricoid: level III above, level IVa below. The same plane splits level V into Va and Vb (' + G + ').',
 'sternocleidomastoid': 'Levels II, III and IVa lie deep to sternocleidomastoid. Its back edge is their posterior limit and the front of level V (' + G + ').',
 'submandibular_gland': 'The submandibular gland lies inside level Ib. Its back edge is the back of level Ib and the front of level II (' + G + ').',
 'internal_jugular_vein': 'Back edge of the internal jugular vein: the line that splits level II into IIa (in front) and IIb (behind) (' + G + ').',
}
OUTL_OLD = 'the brachial plexus, nodal levels and spaces are not outlined yet.'
OUTL_NEW = ('and the brachial plexus are not outlined yet. Nodal levels Ib, II, III, IVa, V and VIIa (retropharyngeal) are drawn by geometry as a teaching guide, not as contours, and need a consultant check. '
            'Their borders follow the 2013 consensus on neck node levels (Grégoire 2014): Ib is the fat around the submandibular gland; II, III and IVa are the space deep to sternocleidomastoid around the carotid and the internal jugular vein, divided by flat planes at the C1 transverse process, the hyoid, the cricoid and 2 cm above the manubrium; '
            'V is the fat between sternocleidomastoid and trapezius, with its lower end estimated; VIIa is a block on the front of the prevertebral muscles medial to the internal carotid. The vessels and muscles keep their own outlines, so each level shows only the tissue between them. '
            'Not drawn: levels Ia, IVb, Vc, VI, VIIb, VIII, IX and X, and the parapharyngeal, retropharyngeal, masticator, carotid, pre-epiglottic and paraglottic spaces.')
def notes(d):
    for k, v in NOTES.items(): d[k] = v
def lm(d):
    for k, v in LM.items(): d[k] = v
def cases(d):
    for c in d:
        if c['id'] == 'headneck': c['outlines'] = c['outlines'].replace(OUTL_OLD, OUTL_NEW); assert OUTL_NEW in c['outlines']
def search(d):
    labels = json.load(open(os.path.join(SITE, 'headneck_labels.json')))
    d['s'] = [e for e in d['s'] if not (e[2] == 'headneck' and re.match(r'nodes_|space_', e[1]))]
    last = max(i for i, e in enumerate(d['s']) if e[2] == 'headneck')
    d['s'][last + 1:last + 1] = [[l['name'], l['key'], 'headneck'] for l in labels if re.match(r'nodes_|space_', l['key'])]
rw('notes.json', notes); rw('landmarks.json', lm); rw('cases.json', cases); rw('search.json', search)
p = os.path.join(SITE, 'viewer.html'); h = open(p).read()
if OUTL_OLD in h: h = h.replace(OUTL_OLD, OUTL_NEW); open(p, 'w').write(h)
assert OUTL_NEW in open(p).read()
print('done')
