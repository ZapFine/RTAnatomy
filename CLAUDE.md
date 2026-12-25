# Anatomy for Radiotherapy (RT Anatomy): rules for every agent

Owner: Omar, a UK clinical oncology registrar. This is a FREE teaching site (not commercial) that teaches radiological anatomy to clinical oncology trainees and therapeutic radiographers. He plans to publish it as a medical education project, so accuracy, licences and credits matter. He reads reports on his phone: keep every message short and plain.

## How the site is built
- `site/` is the whole website: plain HTML, CSS, JavaScript and JSON. No build step, no frameworks. `cloudflare/worker.js` + `wrangler.jsonc` put an access code in front of it. Pushing to `main` deploys to Cloudflare, so `main` must always work.
- Pages: `index.html` (sign in), `home.html`, `modules.html`, `module.html`, `viewer.html` (the scan viewer: Learn, Explore, Quiz, Contour modes; about 1,450 lines, all in one file), `about.html`, shared `site.css` and `site.js`.
- Viewer links: `viewer.html?case=<id>&mode=explore|quiz|learn`, `&find=<structure key>`, `&m=<module>&lesson=<lesson id>`, `&qt=<quiz type>`.
- A scan ("case") with id `X` is made of:
  - a row in `cases.json` (id, title, sub, credit, outlines) AND a matching entry in the `CASES` array inside `viewer.html` (keep both in step), and a title in `search.json`;
  - `X_case.json`: `ct` (list of part files), `seg`, `labels`, `dims` [x,y,z], `lut` (256 Hounsfield values for CT; the volume is stored as 8-bit indexes into it), `mm`, `fig`, optional `phases` (list of {ct, seg} for contrast phases or MRI sequences), `mr: true` for MRI, `pet`/`petScale` for PET;
  - image volume: a NIfTI file, gzipped, then base64 text, split into `X_ct_partNN.txt` files (each under 15 MB; Cloudflare refuses files over 25 MiB). MRI sequences are named `X_<seq>_part00.txt`;
  - outlines: an 8-bit NIfTI label map, gzipped, base64, in `X_seg.b64.txt`; label values match `id` in `X_labels.json`;
  - `X_labels.json`: list of {id, key, name, cat, f (centre as fractions of x,y,z), tier}. `cat` is one of Bones, Vessels, Organs, Muscles, Nervous system, Lymph nodes (add "Spaces" for anatomical spaces). `tier` is core / sup / exp (how early it is shown).
- Teaching content: `modules.json` (modules list their lessons and cases), `lessons.json` (guided steps on a case), `notes.json` (per structure key: what, identify, confuse, relations, radiotherapy relevance), `landmarks.json`, `mcq.json` ({key, stem, opts[5], a, explain}), `search.json` (home-page search index).
- Read the existing gynae case (`gyn_*`), its lessons and its notes before adding anything: they are the house standard for depth, tone and format.

## Rules
1. Start every run with `git pull --rebase`. Read `BACKLOG.md` (what to do next), `AGENT_LOG.md` (what other agents did) and `REVIEW.md`.
2. Do ONE unit of work per run, properly, rather than several half-done.
3. Before every push run `python3 tools/check.py`. Never push if it fails. Look at a screenshot of what you changed on a phone-sized screen (390 px wide) as well: most users are on phones.
4. Commit in small steps with clear messages. Before pushing: `git pull --rebase`, re-run the check, then push to `main`. If another agent changed the same lines, keep their work and re-apply yours. Large scan files: push no more than about 45 MB per commit.
5. Never remove or rewrite another agent's work, scans, lessons or questions unless your task says so. Never touch `cloudflare/worker.js`, `wrangler.jsonc`, the access code or `CODE_HASH`.
6. Accuracy: anatomy must be right. Check facts against standard anatomy and radiology references. Anything generated automatically or drawn by geometry (outlines, nodal regions, spaces) is a teaching approximation: say so in the case's `outlines` text and add it to `REVIEW.md` for Omar or a consultant to check. Never present an unchecked outline as verified.
7. Scans: only openly licensed, de-identified research data that allows redistribution (CC BY 4.0 or CC0 preferred; The Cancer Imaging Archive / NCI Imaging Data Commons, OpenNeuro and similar). Record collection, licence and a plain-English credit in `cases.json`. Follow each dataset's terms. For head scans, use data that is cleared for open sharing and say in `REVIEW.md` if the face is not removed. No patient-identifiable information, ever.
8. Images from other sources (e.g. cadaver photographs): check the licence allows use on a free educational site, credit it on the About page and beside the image, and follow share-alike or non-commercial terms. If the licence is unclear, do not use the image; list it in `REVIEW.md`.
9. Guidelines (RCR, ESTRO, RTOG/NRG, NICE etc.): teach and cite them by name and year, in your own words. Never copy guideline text, figures or atlases. If a recommendation differs between guidelines, say which one you are using.
10. Writing: UK spelling, plain English, short sentences, written for an ST3 clinical oncology trainee. No filler.
11. Keep the site simple: do not add new buttons, modes or options unless your task needs them. Three routes matter to users: Free style (explore any scan), Modules (guided teaching), Test.
12. If the network blocks a host you need (a data source, a model download), do not try to get round it. Note the host in `AGENT_LOG.md` and tell Omar which host to allow in Settings > Capabilities.
13. End every run by: updating `BACKLOG.md` (tick what you did, add what you found), adding 2 to 4 lines to the top of `AGENT_LOG.md` (date, agent name, what changed, anything unfinished), adding anything that needs a human eye to `REVIEW.md`, pushing, and sending Omar ONE short message: what changed, what needs his check, what is next.
