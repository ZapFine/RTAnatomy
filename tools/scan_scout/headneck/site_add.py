import json, re
S='/home/claude/rtanatomy/site/'
CREDIT=("Scan: VAREPOP-APOLLO collection (patient AP-RMFZ), man in his 50s; contrast CT of the neck from above the skull base to the upper chest "
 "(The Cancer Imaging Archive / NCI Imaging Data Commons, CC BY 4.0). The collection supplies this scan as 2 mm axial, coronal and sagittal images; we combined the three onto one 0.8 mm grid. "
 "Above the hard palate only the sagittal images exist, so that part is softer from side to side. The face was removed by the data provider (the black block). "
 "Not normal: a 3 cm cyst at the right tongue base (outlined). There are streaks from dental fillings at the level of C1 and C2, and from dense contrast in the veins at the root of the neck on the right.")
OUTL=("Outlines were made automatically with TotalSegmentator and have not been checked by a consultant. The parotid glands are under-drawn and the hypopharynx outline is only the air that is visible: treat both as drafts. "
 "The mandible was split from the skull by bone density, the skull outline was trimmed to bone, and the cyst was traced by density. The brainstem is not outlined separately (it is inside the brain outline). "
 "The digastric outline is the anterior belly only. The external carotid and vertebral arteries, the cochleae, the eyes, the oral cavity as a whole, the brachial plexus, nodal levels and spaces are not outlined yet.")
row=dict(id='headneck',title='Head and neck',sub='Skull base to clavicles \u00b7 contrast CT',credit=CREDIT,outlines=OUTL)
c=json.load(open(S+'cases.json'))
if not any(x['id']=='headneck' for x in c):
    i=[x['id'] for x in c].index('mpelvis')+1; c.insert(i,row); open(S+'cases.json','w').write(json.dumps(c,indent=0))
# viewer CASES
v=open(S+'viewer.html').read()
if "id: 'headneck'" not in v:
    q=lambda s: s.replace("\\","\\\\").replace("'","\\'")
    ent=("    { id: 'headneck', title: 'Head and neck', sub: 'Skull base to clavicles \u00b7 contrast CT', start: 'thyroid_cartilage',\n      credit: '%s',\n      outlines: '%s' },\n")%(q(CREDIT),q(OUTL))
    k=v.index("    { id: 'pet', title: 'PET-CT'"); v=v[:k]+ent+v[k:]; open(S+'viewer.html','w').write(v)
# search
s=json.load(open(S+'search.json'))
if 'headneck' not in s['t']:
    s['t']['headneck']='Head and neck'; s['s']+=[[l['name'],l['key'],'headneck'] for l in json.load(open(S+'headneck_labels.json'))]; open(S+'search.json','w').write(json.dumps(s))
# modules (text edit keeps the one-line-per-module layout)
m=open(S+'modules.json').read()
old='{"id":"headneck","title":"Head and neck","tag":"Coming soon","colour":"#f472b6","soon":true,"blurb"'
if old in m: m=m.replace(old,old.replace('"soon":true,','"soon":true,"cases":["headneck"],')); open(S+'modules.json','w').write(m)
json.load(open(S+'modules.json'))
N={
"skull_hn":{"what":"The skull as far up as this scan goes. Its floor, the skull base, is made by the sphenoid, temporal and occipital bones. The facial bones at the front are missing because the face was removed from the data.",
 "identify":"Bright bone around the brain. In the midline the clivus slopes down from the pituitary fossa to the foramen magnum. Use the bone window to find the openings: carotid canal, jugular foramen, foramen ovale and foramen magnum.",
 "confuse":"The mastoid air cells and the sphenoid sinus are black (air) inside the bone: they are not fractures or lesions. The mandible is outlined separately.",
 "relations":"Nasopharynx and sphenoid sinus below and in front of the clivus; brainstem behind it. The internal carotid artery enters through the carotid canal; the internal jugular vein and cranial nerves IX to XI leave through the jugular foramen.",
 "rt":"Nasopharyngeal cancer spreads into the skull base (clivus, foramen ovale, cavernous sinus), so the bone window and MRI are both checked. The skull base at the jugular foramen is the top of the retrostyloid nodal level VIIb in the 2013 international consensus (Gr\u00e9goire 2014)."},
"mandible":{"what":"The lower jaw: a horseshoe-shaped body carrying the teeth, an angle, and a ramus on each side ending in the coronoid process and the condyle (temporomandibular joint).",
 "identify":"Thick cortical bone curving round the tongue. Each ramus is sandwiched between masseter on the outside and medial pterygoid on the inside.",
 "confuse":"The outline includes the lower teeth. Metal fillings throw bright and dark streaks across the slices at tooth level: these are artefact, not anatomy.",
 "relations":"Submandibular gland below the body; parotid gland wrapping the back of the ramus; the inferior alveolar nerve enters the inner surface of the ramus and runs in the bone to the chin.",
 "rt":"Organ at risk: high dose can cause osteoradionecrosis, and the risk rises with dose and with tooth extractions after treatment. This is why teeth are assessed before head and neck radiotherapy. Bone invasion makes an oral cavity cancer T4a."},
"parotid_gland":{"what":"The largest salivary gland. It makes watery saliva, mostly when eating. The facial nerve runs through it and divides it into superficial and deep parts; the nerve is not visible on CT.",
 "identify":"Tissue a little darker than muscle (it contains fat) behind the ramus of the mandible, in front of the mastoid and sternocleidomastoid and below the ear canal. The retromandibular vein inside the gland marks the plane of the facial nerve.",
 "confuse":"On this scan the automatic outline is too small: it covers only part of the gland. The real gland fills the space behind the ramus, reaches deep towards the parapharyngeal fat and has a tail down to about the angle of the mandible. Do not confuse the tail with a level II node.",
 "relations":"Masseter and ramus in front; mastoid, sternocleidomastoid and the posterior belly of digastric behind; styloid process, internal carotid artery and internal jugular vein deep to it. The external carotid artery and retromandibular vein pass through it.",
 "rt":"Key organ at risk: sparing it reduces long-term dry mouth. QUANTEC (2010) suggests a mean dose below about 20 Gy to one gland or below about 25 Gy to both; check your local protocol. Nodes inside the gland are level VIII in the 2013 consensus (Gr\u00e9goire 2014)."},
"submandibular_gland":{"what":"A salivary gland that makes most of the saliva at rest (between meals).",
 "identify":"An oval, evenly enhancing gland under the body of the mandible, wrapping round the back edge of mylohyoid.",
 "confuse":"Level Ib nodes lie next to the gland, mostly in front of and lateral to it, never inside it. The facial vein and artery cross its surface.",
 "relations":"Mandible on the outside; mylohyoid and hyoglossus on the inside; the two bellies of digastric below; platysma and skin superficially.",
 "rt":"It lies inside nodal level Ib (Gr\u00e9goire 2014), so it is treated when Ib is. When the opposite side can be spared, keeping its mean dose below about 39 Gy helps resting saliva recover (Murdoch-Kinch 2008); check your local protocol."},
"nasopharynx":{"what":"The top part of the pharynx, behind the nose, from the skull base down to the soft palate. The outline is the air space, not the wall.",
 "identify":"An air space in front of the clivus and the prevertebral muscles. On each side wall look for the bulge of the Eustachian tube opening (torus tubarius) and the recess behind it, the fossa of Rosenm\u00fcller.",
 "confuse":"The two fossae of Rosenm\u00fcller are often not symmetrical, and lymphoid tissue (adenoids) on the roof is normal in young adults.",
 "relations":"Sphenoid sinus and clivus above and behind; the back of the nasal cavity in front; parapharyngeal fat on each side; soft palate and oropharynx below.",
 "rt":"Nasopharyngeal cancer usually starts in the fossa of Rosenm\u00fcller. It spreads early to the retropharyngeal and level II nodes, often on both sides, and up into the skull base. It is treated with radiotherapy, usually with chemotherapy."},
"oropharynx":{"what":"The middle part of the pharynx, from the soft palate down to the hyoid. Its subsites are the tonsils, the tongue base, the soft palate and the back wall. The outline is the air space, not the wall.",
 "identify":"The air space behind the soft palate and tongue. The tonsils lie on the side walls; the valleculae are the two small pockets between the tongue base and the epiglottis.",
 "confuse":"On this scan a cyst at the right tongue base bulges into the airway, so the two sides do not match.",
 "relations":"Tongue base in front; constrictor muscles, retropharyngeal fat and C2 to C3 behind; parapharyngeal fat and the carotid sheath at the sides.",
 "rt":"Oropharyngeal cancers (many are HPV-related) drain first to level II, then III and IV. The retropharyngeal nodes are at risk too, especially with back wall or advanced disease. Tumours of the tongue base and soft palate drain to both sides."},
"hypopharynx":{"what":"The lowest part of the pharynx, from the hyoid to the lower edge of the cricoid, wrapped round the back and sides of the larynx. Its subsites are the two piriform fossae, the back wall and the post-cricoid area. The outline is a draft: only the air that can be seen.",
 "identify":"The piriform fossae are the air pockets on each side of the larynx, between the aryepiglottic fold and the inner surface of the thyroid cartilage. Lower down the hypopharynx is collapsed and is just a soft tissue band behind the cricoid.",
 "confuse":"Do not confuse the piriform fossae with the laryngeal airway, which is in the midline and enclosed by the cartilages.",
 "relations":"Larynx in front; constrictor muscles and prevertebral muscles behind; thyroid cartilage and carotid sheath at the sides; it becomes the oesophagus at the lower edge of the cricoid.",
 "rt":"Hypopharyngeal cancers often present late with nodes. They drain to levels II to IV and the retropharyngeal nodes, and to level VI when the apex of the piriform fossa or the post-cricoid area is involved."},
"soft_palate":{"what":"The mobile muscular flap hanging from the back of the hard palate, ending in the uvula. It closes off the nasopharynx during swallowing.",
 "identify":"A band of soft tissue in the midline between the nasopharynx above and the oropharynx below; easiest on the sagittal view.",
 "relations":"Hard palate in front; tonsils at each side; nasopharynx above; tongue base below.",
 "rt":"A subsite of the oropharynx. It is a midline structure, so its cancers drain to both sides of the neck."},
"tongue":{"what":"The tongue with its muscles. The front two thirds (oral tongue) belong to the oral cavity; the back third (tongue base) belongs to the oropharynx. The line between them is not visible on CT.",
 "identify":"The large muscular mass filling the floor of the mouth. A thin dark fatty line (the lingual septum) marks the midline; genioglossus fans back from the chin.",
 "confuse":"The surface of the tongue base is normally lumpy because of the lingual tonsil. On this scan a cyst sits at the right tongue base: it is outlined separately.",
 "relations":"Mylohyoid and the floor of mouth below; mandible around it; valleculae and epiglottis behind; hyoid at its root.",
 "rt":"Oral tongue cancers drain to levels I to III and can skip to level III or IV; tumours near the midline drain to both sides. Tongue base cancers drain to levels II to IV on both sides. Dose to the oral cavity drives mucositis."},
"cyst_hn":{"what":"A fluid-filled cyst about 3 cm across at the right tongue base, bulging into the vallecula and the oropharynx. It is NOT normal anatomy. The dataset gives no diagnosis; its look is that of a simple retention (vallecular) cyst.",
 "identify":"Round, smooth, thin-walled and evenly dark (about 20 HU, like fluid), with no solid part.",
 "confuse":"A necrotic node or a tumour would have a thick, irregular, enhancing wall and would not sit inside the airway like this.",
 "relations":"Tongue base in front; epiglottis and airway behind and to the left; right side of the hyoid just below it.",
 "rt":"It pushes the airway to the left, so the right vallecula and the top of the larynx are not a good model of normal on this scan. Use the left side for normal anatomy. A reminder to compare the two sides on every scan."},
"brain":{"what":"The lower part of the brain included in a neck scan: temporal lobes, cerebellum and brainstem. The brainstem is not outlined separately on this scan.",
 "identify":"The brainstem (midbrain, pons, medulla) lies in the midline behind the clivus and in front of the fourth ventricle and cerebellum. It becomes the spinal cord at the foramen magnum.",
 "confuse":"CT shows little detail in the posterior fossa because of streaks from the dense skull base; MRI is used to outline the brainstem accurately.",
 "relations":"Clivus and basilar artery in front of the brainstem; cerebellum behind; temporal lobes in the middle cranial fossae, just above the skull base.",
 "rt":"The brainstem and temporal lobes are organs at risk in nasopharyngeal and skull base radiotherapy. QUANTEC (2010) gives a maximum of 54 Gy to the whole brainstem; check your local protocol."},
"masseter":{"what":"A muscle of chewing. It runs from the zygomatic arch down to the outer surface of the ramus and angle of the mandible, and closes the jaw.",
 "identify":"The thick muscle on the outer side of the ramus, just under the skin of the cheek.",
 "confuse":"Medial pterygoid mirrors it on the inner side of the ramus.",
 "relations":"The parotid gland overlaps its back edge and the parotid duct crosses its surface; buccal fat lies in front.",
 "rt":"Dose to the chewing muscles (masseter and pterygoids) is linked to trismus. Tumour reaching the masticator space is advanced disease."},
"medial_pterygoid":{"what":"A muscle of chewing. It runs from the pterygoid plates down and out to the inner surface of the angle of the mandible, and closes the jaw.",
 "identify":"The muscle on the inner side of the ramus, sloping from the skull base towards the angle of the jaw.",
 "confuse":"Lateral pterygoid lies above it and runs horizontally.",
 "relations":"Ramus on the outside, with the inferior alveolar and lingual nerves between them; parapharyngeal fat on the inside.",
 "rt":"It forms the outer wall of the parapharyngeal space, a common route of tumour spread. Invasion by an oropharyngeal cancer is T4a. Dose to it is linked to trismus."},
"lateral_pterygoid":{"what":"A muscle of chewing. It runs almost horizontally from the lateral pterygoid plate and the sphenoid back to the neck of the mandibular condyle and the jaw joint. It opens the jaw and moves it side to side.",
 "identify":"A horizontal muscle high in the infratemporal fossa, just under the skull base, ending at the condyle.",
 "confuse":"Medial pterygoid lies below it and runs down to the angle of the jaw.",
 "relations":"Skull base and foramen ovale (mandibular nerve, V3) just above and medial; maxillary artery runs across it; medial pterygoid below.",
 "rt":"Nasopharyngeal cancer can spread sideways into it; the pterygoid muscles are part of T staging. Fibrosis after high dose causes trismus."},
"digastric":{"what":"A muscle with two bellies joined by a tendon at the hyoid. The anterior belly runs from the inside of the chin to the hyoid; the posterior belly runs from the mastoid to the hyoid. Only the anterior belly is outlined here.",
 "identify":"The anterior bellies are two straps under the chin, below mylohyoid, easiest on the coronal view.",
 "confuse":"Mylohyoid is the thin sheet above the anterior bellies and forms the floor of the mouth.",
 "relations":"Submandibular gland between the two bellies and the mandible; the posterior belly crosses the internal jugular vein and carotid arteries.",
 "rt":"Level Ia (submental nodes) lies between the two anterior bellies; level Ib lies lateral to them (Gr\u00e9goire 2014). The posterior belly is a guide to the upper part of level II."},
"optic_nerve":{"what":"The nerve of sight. It runs from the back of the eye through the optic canal to the chiasm, which sits above the pituitary gland.",
 "identify":"A soft tissue cord in the fat at the back of the orbit, heading towards the optic canal. On this scan only the back part is present: the eyes were removed with the face.",
 "relations":"Surrounded by the eye muscles in the orbit; the ophthalmic artery runs with it in the optic canal; the sphenoid sinus is just medial.",
 "rt":"Organ at risk in nasopharyngeal, sinonasal and skull base radiotherapy. QUANTEC (2010) gives a maximum of 55 Gy to the optic nerves and chiasm; check your local protocol."},
"cvertebra":{"what":"A cervical vertebra (C3 to C7): a small body, a wide canal and, on each side, a hole in the transverse process for the vertebral artery (C6 and above).",
 "identify":"Count down from C2, the vertebra with the peg (dens). C7 has the longest spinous process.",
 "confuse":"Counting from below is unreliable on a neck scan: always start at C2.",
 "relations":"Prevertebral muscles, pharynx and oesophagus in front; spinal cord in the canal; the roots of the brachial plexus (C5 to T1) leave between the vertebrae and pass between the anterior and middle scalene muscles.",
 "rt":"Rough levels: hyoid at C3, thyroid cartilage at C4 to C5, cricoid at C6. The nodal levels are defined by the hyoid and the cricoid, not by the vertebrae (Gr\u00e9goire 2014), but the vertebral level helps when tumour has distorted the larynx."},
"tvertebra":{"what":"An upper thoracic vertebra. Each one carries a rib on each side.",
 "identify":"Count down from C7; the first rib joins T1.",
 "relations":"Oesophagus and trachea in front; lung apices at each side; spinal cord in the canal.",
 "rt":"The top of the manubrium lies at about T2 to T3. In the 2013 consensus the lower neck levels (IVb and VI) stop at the top of the manubrium (Gr\u00e9goire 2014)."},
}
n=json.load(open(S+'notes.json')); add=[k for k in N if k not in n]
for k in add: n[k]=N[k]
open(S+'notes.json','w').write(json.dumps(n,indent=0,ensure_ascii=False)); print('notes added',add)
