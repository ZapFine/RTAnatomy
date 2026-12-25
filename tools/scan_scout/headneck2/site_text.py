"""Case row, viewer entry, search and note wording for the new `headneck` scan. Exact-text edits, so other people's changes in the same files are kept."""
import json, re, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'site') + '/'
CREDIT = ("Scan: CPTAC-CM collection (patient C3L-06113), a woman aged 70 with skin melanoma; contrast CT of the neck with 0.75 mm slices every 0.5 mm, from the orbits to the upper chest, resampled to 0.68 mm cubes "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). The arteries are brighter than the veins. The middle of the face was removed by the data provider (the black block), so the nose, the front of the palate and the front of the eyes are missing. "
 "She has no teeth. The contrast was injected into the left arm: the veins at the left root of the neck are very bright and throw streaks. We saw no mass in the neck, but the scan has not been reported by a radiologist for this site.")
def outl(old):
    new = old
    for a, b in [("The parotid glands are under-drawn and the hypopharynx outline is only the air that is visible: treat both as drafts. ", "The hypopharynx outline is only the air that is visible: treat it as a draft. "),
                 ("the skull outline was trimmed to bone, and the cyst was traced by density.", "the skull outline was trimmed to bone, and the common, internal and external carotid arteries were traced by brightness (the main trunk of the external carotid only, not its branches)."),
                 ("V is the fat between sternocleidomastoid and trapezius, with its lower end estimated;", "V is the fat between sternocleidomastoid and trapezius, drawn only down to the lower edge of the cricoid (Va);"), ("Not drawn: levels Ia, IVb, Vc,", "Not drawn: levels Ia, IVb, Vb, Vc,"),
                 ("The external carotid and vertebral arteries, the cochleae, the eyes, the oral cavity", "The vertebral arteries, the cochleae, the eye muscles, the oral cavity")]:
        assert a in new or b in new, a; new = new.replace(a, b)
    return new
def sub(name, f):
    p = S + name; t = open(p, encoding='utf8').read(); u = f(t); json.loads(u) if name.endswith('.json') else None; open(p, 'w', encoding='utf8').write(u)
C = json.load(open(S + 'cases.json')); row = next(c for c in C if c['id'] == 'headneck'); OC, OO = row['credit'], row['outlines']; NO = outl(OO); NS = 'Orbits to clavicles \u00b7 contrast CT'; OS = row['sub']
def cases(t):
    for a, b in ((OC, CREDIT), (OO, NO)):
        n = 0
        for asc in (True, False):
            x = json.dumps(a, ensure_ascii=asc)
            if x in t and not n: t = t.replace(x, json.dumps(b, ensure_ascii=asc)); n = 1
        assert n
    return t.replace(json.dumps(OS), json.dumps(NS)).replace(json.dumps(OS, ensure_ascii=False), json.dumps(NS, ensure_ascii=False))
def viewer(t):
    q = lambda s: s.replace('\\', '\\\\').replace("'", "\\'")
    assert t.count(q(OC)) == 1 and t.count(q(OO)) == 1; return t.replace(q(OC), q(CREDIT)).replace(q(OO), q(NO)).replace(OS, NS)
N = {
 'parotid_gland': {'confuse': ['On this scan the automatic outline is too small: it covers only part of the gland. The real gland fills', 'The gland is not just the part under the skin. It fills']},
 'oropharynx': {'confuse': ['On this scan a cyst at the right tongue base bulges into the airway, so the two sides do not match.', 'The two sides are often a little uneven, because lymphoid tissue in the tonsils and tongue base varies. A one-sided bulge with a different texture, or a node beside it, needs a proper look.']},
 'tongue': {'confuse': [' On this scan a cyst sits at the right tongue base: it is outlined separately.', ' Contrast-filled lingual vessels run through it and look like bright dots.']},
 'mandible': {'confuse': ['The outline includes the lower teeth. Metal fillings throw', 'The woman in our head and neck scan has no teeth. In most patients metal fillings throw']},
 'optic_nerve': {'identify': [' On this scan only the back part is present: the eyes were removed with the face.', ' It leaves the back of the globe slightly to the nasal side.']},
 'eye': {'identify': ['On T1 the vitreous is dark', 'On CT it is an even grey sphere in dark orbital fat. On T1 the vitreous is dark'], 'confuse': ['Here the face in front of the eyes was removed to protect identity, so the lids are cut off.', 'On our scans the face in front of the eyes was removed to protect identity, so the lids and sometimes the lens are cut off.']},
 'lens': {'identify': ['A small oval at the front of the globe:', 'On CT a small disc, brighter than the vitreous, at the front of the globe. On MRI a small oval in the same place:']},
 'nodes_level1b': {'rt': ['Drawn here as the fat around the gland only: this patient is slim and the band is thin. A teaching guide, not a contour.', 'Drawn here as the fat around the gland only. A teaching guide, not a contour.']},
 'nodes_level4': {'rt': [' It is small on this scan, more so on the right, where streaks from dense contrast in the veins spoil the picture: a teaching guide, not a contour.', ' Dense contrast in the left veins throws streaks across the lowest slices: a teaching guide, not a contour.']},
 'nodes_level5': {'rt': ['The transverse cervical vessels could not be traced, so the lower end is set about 1 cm above the clavicles, and this patient is slim with raised shoulders, so the band is thin and differs between the sides: the least certain of the levels on this scan. A teaching guide, not a contour.', 'Only the part above the lower edge of the cricoid (Va) is drawn on this scan: Vb, below it, is wide and hard to bound by geometry here, so scroll down and follow it by eye. A teaching guide, not a contour.']},
 'nodes_level7a': {'rt': ['It is wider and thicker than the true fat plane, and the top is in the part of the scan spoiled by dental streaks: a teaching guide, not a contour.', 'It is wider and thicker than the true fat plane: a teaching guide, not a contour.']},
}
ECA = {"what": "The branch of the common carotid artery that supplies the face, scalp, tongue and thyroid. It starts at the carotid bifurcation, usually about the level of the upper edge of the thyroid cartilage or the hyoid.",
 "identify": "Find the common carotid and scroll up until it splits. The external carotid is usually the front and inner of the two, and it gives off branches in the neck. The internal carotid lies behind and to the outside, and has no branches in the neck. Follow the external carotid up into the parotid gland.",
 "confuse": "The internal carotid artery, which can swap sides with it just above the split; the facial and retromandibular veins; a small enhancing node beside the vessels.",
 "relations": "Internal carotid artery behind and lateral at first; posterior belly of digastric crossing it; retromandibular vein beside it in the parotid.",
 "rt": "Not a routine organ at risk. It runs through the front of nodal level II, so its branches are a common mimic of a small node. The bifurcation is a handy landmark near the level II and III border, but the levels are set by the hyoid, not by the vessel (Gr\u00e9goire 2014)."}
def notes(t):
    d = json.loads(t)
    for k, fs in N.items():
        for f, (a, b) in fs.items(): assert b in d[k][f] or a in d[k][f], (k, f); d[k][f] = d[k][f].replace(a, b)
    d.pop('cyst_hn', None); d.setdefault('external_carotid_artery', ECA)
    for kw in (dict(indent=0), dict(indent=0, ensure_ascii=False), dict(ensure_ascii=False), dict(), dict(indent=1), dict(indent=1, ensure_ascii=False)):
        if json.dumps(json.loads(t), **kw) == t.rstrip('\n'): return json.dumps(d, **kw) + ('\n' if t.endswith('\n') else '')
    raise SystemExit('notes.json: format not matched')
def search(t):
    d = json.loads(t); i = [j for j, e in enumerate(d['s']) if e[2] == 'headneck'][0]; L = json.load(open(S + 'headneck_labels.json')); r = [e for e in d['s'] if e[2] != 'headneck']
    r[i:i] = [[l['name'], l['key'], 'headneck'] for l in L]; e = dict(d, s=r)
    for kw in (dict(), dict(ensure_ascii=False)):
        if json.dumps(d, **kw) == t.rstrip('\n'): return json.dumps(e, **kw) + ('\n' if t.endswith('\n') else '')
    raise SystemExit('search.json: format not matched')
if OC != CREDIT: sub('viewer.html', viewer); sub('cases.json', cases)
sub('notes.json', notes); sub('search.json', search); print('text done')
