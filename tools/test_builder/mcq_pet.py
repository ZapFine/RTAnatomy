#!/usr/bin/env python3
"""Tags the existing PET-CT MCQs in site/mcq.json for the PET-CT module test ("m": "pet", an id, a region and a label)
and adds the new PET-CT MCQs (pm..) and clinical questions (pc.., "set": "clinical").
Safe to run twice: questions that already have their id are left alone.
Run from the repo root:  python3 tools/test_builder/mcq_pet.py
Clinical questions: each fact was read in the named source on 2026-12-20 (see REVIEW.md); nothing is asked that could not be read.
Not used: the ESTRO ACROP lung guideline (Nestle 2018): only its abstract could be opened."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'mcq.json')
M = json.load(open(P))
BA, NU, AB, CL = 'PET basics and reference levels', 'Normal uptake', 'Abnormal or not', 'Staging and planning (clinical)'
# existing questions: start of stem -> (region, label)
TAG = [
 ('Which structure is normally the most FDG-avid', NU, 'Bladder: the hottest normal structure'),
 ('Which organ is used as the main reference level', BA, 'Liver as the reference level'),
 ('The heart muscle is intensely FDG-avid', NU, 'Heart muscle uptake'),
 ('A small hot spot lies on psoas at L4', AB, 'Urine in the ureter or a node'),
 ('The spleen is hotter than the liver', AB, 'Spleen after G-CSF'),
 ('Which feature makes the right lung mass likely', AB, 'What makes uptake abnormal'),
 ('Which of these is a common cause of a false-positive', AB, 'False positives in the lung'),
 ('Which lung lesion may be falsely negative', AB, 'False negatives in the lung'),
 ('How soon after radiotherapy is FDG PET', AB, 'Timing of PET after radiotherapy'),
 ('When drawing a GTV for lung cancer with PET-CT', AB, 'PET and the lung GTV'),
 ('A focal hot nodule is seen in the thyroid', AB, 'Focal thyroid uptake'),
 ('Which bone metastases may be falsely negative', AB, 'Sclerotic bone metastases'),
 ('Which tracer would you choose to stage a neuroendocrine', BA, 'Tracer for neuroendocrine tumours'),
]
def q(i, key, region, label, stem, opts, a, explain, clinical=False):
    o = {'key': key, 'stem': stem, 'opts': opts, 'a': a, 'explain': explain, 'case': 'pet'}
    if clinical: o['set'] = 'clinical'
    o.update(id=i, m='pet', region=region, label=label); return o
CHK = ' Needs consultant check.'
NEW = [
 q('pm14', 'tumour', BA, 'Why FDG stays in cells', 'Why does FDG build up in cells that use a lot of glucose?',
   ['It binds to DNA', 'It is taken up like glucose and then trapped in the cell', 'It is stored as fat', 'It sticks to the cell membrane only', 'It is made inside the cell'], 1,
   'FDG is a glucose analogue labelled with fluorine-18. It enters cells on glucose transporters and is phosphorylated, but cannot go further down the glucose pathway, so it stays in the cell.'),
 q('pm15', 'liver', BA, 'What SUV corrects for', 'The standardised uptake value (SUV) is the measured activity in tissue corrected for which two things?',
   ['Injected dose and body weight', 'Age and sex', 'Blood glucose and height', 'Tumour size and depth', 'Heart rate and blood pressure'], 0,
   'SUV is the activity concentration in the tissue divided by the injected activity per unit of body weight. It still varies with scanner, uptake time and blood glucose, so it is a guide and not a cut-off.'),
 q('pm16', 'aorta', BA, 'Where blood pool is measured', 'Where is the "blood pool" reference level measured on an FDG PET-CT?',
   ['In the bladder', 'In the blood of the aorta in the mediastinum', 'In the liver', 'In the femoral head', 'In the brain'], 1,
   'Mediastinal blood pool is the lower reference level and liver is the upper one. Uptake at or below blood pool is generally not significant.'),
 q('pm17', 'tumour', BA, 'Resolution of PET', 'Why should the edge of a tumour not be drawn from the PET picture alone?',
   ['PET has a resolution of only about 4 to 6 mm, so edges are blurred', 'PET cannot show the chest', 'PET shows only bone', 'The PET is always upside down', 'PET pictures cannot be fused with CT'], 0,
   'PET is blurred by its limited resolution and by breathing during the minutes it takes to acquire. It finds disease; the CT gives the sharp edge.'),
 q('pm18', 'lung_right', NU, 'Normal lung uptake', 'What is the normal FDG uptake of aerated lung?',
   ['Higher than liver', 'About the same as liver', 'About the same as blood pool', 'Very low, well below blood pool', 'The same as the bladder'], 3,
   'Normal lung is nearly cold (SUV about 0.3 on this scan), so any focal uptake stands out. Infection, inflammation and radiation pneumonitis are hot as well as tumour.'),
 q('pm19', 'heart', NU, 'Brain uptake', 'Why is FDG PET poor at finding brain metastases?',
   ['The skull blocks the signal', 'FDG does not reach the brain', 'Normal brain is very hot, so lesions are hidden', 'The brain is outside every PET field of view', 'Brain metastases never use glucose'], 2,
   'The brain runs on glucose, so normal grey matter is intensely FDG-avid and hides metastases. MRI is the test for brain metastases.'),
 q('pm20', 'kidney_right', NU, 'Where the kidney is hot', 'Which part of a normal kidney is hottest on FDG PET?',
   ['The cortex', 'The fat around the kidney', 'The renal vein', 'The capsule', 'Urine in the calyces and renal pelvis'], 4,
   'FDG is filtered by the kidney and not reabsorbed, so urine is hot. The cortex has only mild uptake; the intense part is urine in the collecting system.'),
 q('pm21', 'spleen', NU, 'Spleen compared with liver', 'How does normal spleen uptake compare with liver?',
   ['Spleen is much hotter', 'Spleen is a little lower than liver', 'Spleen has no uptake at all', 'Spleen equals the bladder', 'Spleen equals the heart'], 1,
   'Normal spleen is a little less active than liver (about 1.6 against 2.1 on this scan). Spleen hotter than liver suggests stimulation (G-CSF, chemotherapy, infection) or lymphoma.'),
 q('pm22', 'colon', NU, 'Metformin and the colon', 'Intense uptake follows the whole colon in a patient with diabetes. Which drug is the likely cause?',
   ['Insulin', 'Metformin', 'Gliclazide', 'Dexamethasone', 'Ondansetron'], 1,
   'Metformin causes intense FDG uptake along the bowel, most of all the colon. It follows the shape of the bowel over many slices and does not match a mass on CT.'),
 q('pm23', 'thyroid_gland', AB, 'Diffuse thyroid uptake', 'Both lobes of the thyroid show even, diffuse FDG uptake with no nodule on CT. What is the most likely cause?',
   ['Thyroiditis', 'Thyroid cancer', 'Metastases', 'Lymphoma', 'Brown fat'], 0,
   'Diffuse thyroid uptake is usually thyroiditis. Focal uptake in a nodule is different: it carries a real risk of cancer and needs an ultrasound.'),
 q('pm24', 'vertebrae_T8', AB, 'Diffuse marrow uptake', 'Every vertebra shows even, raised uptake two weeks after chemotherapy with G-CSF. What does this most likely mean?',
   ['Widespread bone metastases', 'Marrow stimulation', 'Osteoporosis', 'Radiation damage to the marrow', 'Paget disease'], 1,
   'Diffuse, even marrow uptake follows G-CSF, chemotherapy or anaemia. Focal uptake in one vertebra suggests a metastasis or a fracture.'),
 q('pm25', 'liver', AB, 'Breathing and the diaphragm', 'A hot focus appears to lie in the right lung base on the fused picture, but the CT shows normal lung there and a lesion in the dome of the liver. What is the likely explanation?',
   ['A second tumour in the lung', 'Breathing: the PET and the CT were acquired at different positions of the diaphragm', 'Contrast in the liver', 'Brown fat', 'Urine'], 1,
   'PET is acquired over minutes of breathing and the CT in seconds, so lesions near the diaphragm can be put in the wrong place on the fused picture.'),
 q('pm26', 'hip_right', AB, 'Uptake beside metal', 'A band of apparent uptake lies beside a metal hip replacement on the fused picture. Which images help to show whether it is real?',
   ['The CT in lung windows', 'The non-attenuation-corrected PET images', 'A repeat CT with contrast', 'The scout view', 'The sagittal view'], 1,
   'Metal and dense contrast can create false hot spots when the CT is used to correct the PET for attenuation. Real uptake is still there on the non-attenuation-corrected images.'),
 q('pm27', 'iliopsoas_left', AB, 'High blood glucose', 'How does a high blood glucose at the time of injection affect an FDG PET?',
   ['It has no effect', 'Tumour uptake falls, so disease can be missed', 'Tumour uptake rises', 'The bladder becomes cold', 'The liver becomes cold'], 1,
   'Glucose competes with FDG for uptake, so a high blood glucose lowers tumour uptake. Insulin drives FDG into muscle instead. Both can cause false negatives.'),
 q('pm28', 'urinary_bladder', AB, 'Cancers with low FDG uptake', 'Which of these cancers most often shows little FDG uptake?',
   ['Squamous cell carcinoma of the lung', 'Hodgkin lymphoma', 'Prostate adenocarcinoma', 'Squamous cell carcinoma of the anus', 'Diffuse large B-cell lymphoma'], 2,
   'Prostate cancer is often not FDG-avid, and urine in the bladder next to it is intensely hot. PSMA PET is used instead. The other four are reliably FDG-avid.'),
 q('pm29', 'urinary_bladder', NU, 'Hot urine in the pelvis', 'Why can FDG PET miss disease in the cervix or a pelvic node close to the bladder?',
   ['The pelvis is outside the field of view', 'Pelvic tumours do not take up FDG', 'Intense activity in the urine hides uptake next to it', 'Bowel gas blocks the signal', 'The hips cause streaks on PET'], 2,
   'The bladder is usually the hottest thing on the scan. Its activity can hide or mimic disease beside it. Emptying the bladder just before the scan, diuretics or late images help.'),
 q('pm30', 'sacrum', AB, 'Sacrum after pelvic radiotherapy', 'A year after pelvic radiotherapy, FDG uptake runs down both sacral alae. Which finding on the CT supports a benign cause?',
   ['A fracture line with sclerosis in the bone window', 'A soft tissue mass', 'Enlarged pelvic nodes', 'A lytic hole in the bone', 'A full bladder'], 0,
   'Insufficiency fractures of the sacrum after pelvic radiotherapy are FDG-avid and can look like metastases. Look for fracture lines in the bone window; MRI helps if unsure.'),
 q('pm31', 'liver', BA, 'Fasting before FDG PET', 'For how long, at least, should a patient without diabetes fast before the FDG injection, according to the EANM procedure guideline (2015)?',
   ['1 hour', '4 hours', '12 hours', '24 hours', 'No fasting is needed'], 1,
   'The EANM procedure guideline for FDG tumour imaging (version 2.0, 2015) asks for at least 4 hours with nothing but plain water. Food raises insulin, which sends FDG into muscle and heart and away from tumour.'),
 q('pm32', 'liver', BA, 'Blood glucose limit', 'In the EANM procedure guideline (2015), above which blood glucose should a clinical FDG PET normally be rescheduled?',
   ['4 mmol/L', '7 mmol/L', '11 mmol/L', '15 mmol/L', '20 mmol/L'], 2,
   'The EANM guideline (version 2.0, 2015) allows a clinical scan when blood glucose is below 11 mmol/L (about 200 mg/dL). At or above this the scan should usually be rescheduled.'),
 # clinical
 q('pc01', 'tumour', CL, 'PET to treatment: how recent (IAEA 2014)', 'A PET-CT is used to draw the target volume for radical radiotherapy of non-small cell lung cancer. According to the IAEA consensus report (2014), radiotherapy should start no later than how long after the PET-CT?',
   ['1 week', '4 weeks', '8 weeks', '12 weeks', '6 months'], 1,
   'The IAEA consensus report 2014 (Konert et al, 2015) says radiotherapy should start no later than 4 weeks after the PET-CT, because the tumour can grow and spread in the meantime.' + CHK, True),
 q('pc02', 'lung_right', CL, 'Position for a planning PET-CT (IAEA 2014)', 'How should the patient lie for a PET-CT that will be used to draw lung target volumes (IAEA consensus report 2014)?',
   ['On the curved diagnostic couch with arms down', 'Prone', 'In the radiotherapy treatment position, on a flat couch top with the positioning devices used for treatment', 'Sitting', 'In any position, because the pictures can be reshaped afterwards'], 2,
   'The IAEA consensus report 2014 prefers a single PET-CT in the treatment position, on a flat radiotherapy couch top with the positioning devices (arms usually above the head). It advises against co-registering a staging scan done in a different position, and against deformable registration for this purpose.' + CHK, True),
 q('pc03', 'tumour', CL, 'Automatic PET contours (IAEA 2014)', 'What does the IAEA consensus report (2014) say about automatic PET contours when drawing the lung GTV?',
   ['Use them unchanged', 'Do not use them unchanged: the final contour rests on visual reading of PET and CT', 'Use a threshold of 40% of SUVmax for every tumour', 'Use an SUV of 2.5 for every tumour', 'Never look at the PET'], 1,
   'The IAEA consensus report 2014 does not recommend unmodified automatic delineation, and found no agreement on which automatic method is best. The final contour is a visual judgement, ideally by a clinical oncologist working with a nuclear medicine physician or PET radiologist.' + CHK, True),
 q('pc04', 'tumour', CL, 'Tumour and collapsed lung (IAEA 2014)', 'A central lung tumour has collapsed the lobe beyond it, and tumour and collapse look the same on CT. How does the IAEA consensus report (2014) suggest the GTV edge is found there?',
   ['Include the whole collapsed lobe', 'Follow the FDG-avid area on the PET', 'Use bone windows', 'Add 2 cm to the bronchus', 'It cannot be drawn'], 1,
   'Where CT is unreliable because of atelectasis or pneumonia beyond the tumour, the IAEA consensus report 2014 uses the FDG-avid area to separate tumour from collapsed lung.' + CHK, True),
 q('pc05', 'tumour_2', CL, 'Biopsy-proven node that is PET negative (IAEA 2014)', 'A mediastinal node is not FDG-avid, but endobronchial ultrasound biopsy shows cancer in it. In the IAEA consensus report (2014), is it part of the nodal GTV?',
   ['No: only FDG-avid nodes are included', 'Yes: any biopsy-proven node is included', 'Only if it is over 2 cm', 'Only if it is next to the primary', 'Only after a second PET'], 1,
   'In the IAEA consensus report 2014 the nodal GTV is the nodes judged involved on PET, plus any node proven by biopsy, even when PET is negative. Enlarged nodes that are PET negative need not always be included.' + CHK, True),
 q('pc06', 'lung_left', CL, 'PET and breathing (IAEA 2014)', 'A PET is acquired in free breathing and a 4D-CT is also available. According to the IAEA consensus report (2014), how are they used for the GTV?',
   ['Draw the GTV on the PET and ignore the 4D-CT', 'Base the GTV on the 4D-CT and use the PET to tell tumour from non-tumour', 'Average the two volumes', 'Use the smaller volume', 'Use the PET for the primary and the CT for nothing'], 1,
   'A free-breathing PET is blurred by breathing and shows the average position of the tumour. The IAEA consensus report 2014 bases the GTV on the 4D-CT when there is one and uses PET to decide what is tumour. A PET volume does not reliably show the full range of motion of small or mobile tumours.' + CHK, True),
 q('pc07', 'lung_right', CL, 'CT windows for the lung GTV (IAEA 2014)', 'Which CT window does the IAEA consensus report (2014) advise for the edge of a tumour that is surrounded by lung?',
   ['Bone window', 'Lung window', 'Soft tissue (mediastinal) window', 'Brain window', 'Any window'], 1,
   'The IAEA consensus report 2014 uses lung windows where tumour borders lung, and soft tissue windows for nodes and for tumour against the mediastinum or chest wall.' + CHK, True),
 q('pc08', 'esophagus', CL, 'PET for planning: RCR indications (2022)', 'For which of these cancers does the RCR and RCP guidance "Evidence-based indications for the use of PET-CT in the United Kingdom" (2022) list radiotherapy planning and volume delineation as an indication for FDG PET-CT?',
   ['Oesophageal cancer', 'Prostate cancer', 'Renal cell cancer', 'Hepatocellular cancer', 'Bladder cancer'], 0,
   'The RCR and RCP indications (2022) list FDG PET-CT for radiotherapy planning and volume delineation of oesophageal and oesophago-gastric junction cancers, as well as for staging. The same document notes that many renal cell and hepatocellular cancers are not FDG-avid.' + CHK, True),
 q('pc09', 'thyroid_gland', CL, 'PET after head and neck chemoradiotherapy (RCR 2022)', 'When does the RCR and RCP guidance on PET-CT indications (2022) place the response PET-CT after chemoradiotherapy for head and neck cancer?',
   ['1 to 2 weeks after', '4 weeks after', '3 to 6 months after', '12 months after', 'It is not an indication'], 2,
   'The RCR and RCP indications (2022) list response assessment 3 to 6 months after chemoradiotherapy. Earlier scans are confused by inflammation from treatment.' + CHK, True),
 q('pc10', 'hip_left', CL, 'PET in anal cancer (RCR 2022)', 'For which patients with anal cancer does the RCR and RCP guidance on PET-CT indications (2022) list FDG PET-CT for staging?',
   ['All T1 tumours', 'T2 to T4 tumours suitable for radical treatment', 'Only after surgery', 'Only if the inguinal nodes can be felt', 'It is not listed'], 1,
   'The RCR and RCP indications (2022) list staging of T2 to T4 anal tumours suitable for radical treatment, and reassessment after radical chemoradiotherapy. PET often changes the nodal stage, for example by showing inguinal or pelvic nodes, and so changes the volumes.' + CHK, True),
 q('pc11', 'vertebrae_C7', CL, 'Tracer for meningioma volumes (RCR 2022)', 'Which PET tracer does the RCR and RCP guidance on PET-CT indications (2022) list for defining the radiotherapy target volume of a meningioma?',
   ['FDG', 'A gallium-68 DOTA-peptide such as DOTATATE', 'PSMA', 'Fluoride', 'Choline'], 1,
   'Meningiomas express somatostatin receptors. The RCR and RCP indications (2022) list gallium-68 DOTATATE PET for delineating meningioma before resection and for defining the radiotherapy target volume. FDG is poor in the brain because normal brain is hot.' + CHK, True),
 q('pc12', 'liver', CL, 'Deauville score 3 (Barrington 2014)', 'At the end of chemotherapy for lymphoma, the hottest residual node has uptake above mediastinal blood pool but not above liver. What is the Deauville score, and what does it usually mean after standard treatment?',
   ['Score 1: no uptake', 'Score 2: partial response', 'Score 3: probably complete metabolic response', 'Score 4: residual disease', 'Score 5: progression'], 2,
   'In the five-point scale (Barrington et al, 2014, the imaging consensus behind the Lugano classification) score 3 is uptake above mediastinum but not above liver. Scores 1 and 2 are complete metabolic response, and score 3 probably is too after standard treatment. Scores 4 and 5 at the end of treatment mean residual disease.' + CHK, True),
]
done = {x.get('id') for x in M}; n = 0
for i, (start, region, label) in enumerate(TAG):
    hit = [x for x in M if x.get('case') == 'pet' and x['stem'].startswith(start)]
    assert len(hit) == 1, (start, len(hit)); x = hit[0]
    if not x.get('id'): n += 1; x.update(id='pm%02d' % (i + 1), m='pet', region=region, label=label)
add = [x for x in NEW if x['id'] not in done]; M += add
json.dump(M, open(P, 'w'), indent=0, ensure_ascii=False)
print('tagged', n, 'added', len(add), '| pet pool:', sum(1 for x in M if x.get('m') == 'pet' and not x.get('set')), 'MCQs,', sum(1 for x in M if x.get('m') == 'pet' and x.get('set')), 'clinical')
