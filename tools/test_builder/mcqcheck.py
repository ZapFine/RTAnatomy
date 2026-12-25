#!/usr/bin/env python3
"""Checks every MCQ in site/mcq.json: 5 different options, a valid answer, a unique id, a key that is on the question's scan,
near-duplicate stems, answers spread evenly over positions 1 to 5, and how often the right answer is the longest (chance is 20%).
  python3 tools/test_builder/mcqcheck.py            report (exit 1 on an error)
  python3 tools/test_builder/mcqcheck.py --blind hm tm ...   print stems and shuffled options with no answers, for a blind pass
  python3 tools/test_builder/mcqcheck.py --mark FILE         mark a blind pass: FILE has lines "id letter" """
import json, os, sys, re, difflib, collections, random
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site')
load = lambda n: json.load(open(os.path.join(SITE, n)))
M = load('mcq.json')
def shuffled(q): o = list(q['opts']); random.Random('blind' + q['id']).shuffle(o); return o
if '--blind' in sys.argv:
    pre = tuple(sys.argv[2:])
    for q in sorted((q for q in M if q.get('id', '').startswith(pre)), key=lambda q: random.Random(q['id']).random()):
        print(q['id'], q['stem'], '|', ' '.join('%s) %s;' % (l, o) for l, o in zip('ABCDE', shuffled(q))))
    sys.exit()
if '--mark' in sys.argv:
    by = {q.get('id'): q for q in M}; n = 0
    for t in re.findall(r'(\w\w\d\d)\s+([A-E])', open(sys.argv[2]).read()):
        q = by[t[0]]; n += 1; g = shuffled(q)['ABCDE'.index(t[1])]
        if g != q['opts'][q['a']]: print('DISAGREE', t[0], q['stem'], '\n   blind:', g, '\n   key:  ', q['opts'][q['a']])
    print(n, 'marked'); sys.exit()
bad = []; keys = {}
for c in load('cases.json'):
    i = load(c['id'] + '_case.json'); keys[c['id']] = {l['key'] for l in load(i.get('labels') or c['id'] + '_labels.json')}
allk = set().union(*keys.values()); ids = collections.Counter(q.get('id') for q in M if q.get('id')); bad += ['repeated id ' + i for i, n in ids.items() if n > 1]
for q in M:
    w = q.get('id') or q['stem'][:40]
    if len(q['opts']) != 5 or len({o.lower() for o in q['opts']}) != 5 or q['a'] not in range(5): bad.append(w + ': options or answer')
    if q['key'] not in (keys.get(q['case'], set()) if q.get('case') else allk): bad.append(f"{w}: key {q['key']} is not on {q.get('case') or 'any scan'}")
near = []
for i, q in enumerate(M):
    for r in M[:i]:
        s = difflib.SequenceMatcher(None, q['stem'].lower(), r['stem'].lower())
        if s.quick_ratio() > .8 and s.ratio() > .8: near.append((r.get('id'), q.get('id'), r['stem'][:90], q['stem'][:90]))
g = collections.defaultdict(list)
for q in M: g[(q.get('id') or '--')[:2]].append(q)
for k, v in g.items():
    lg = sum(1 for q in v if len(q['opts'][q['a']]) > max(len(o) for i, o in enumerate(q['opts']) if i != q['a']))
    print(k, len(v), 'positions', [sum(1 for q in v if q['a'] == p) for p in range(5)], 'right answer longest %d%%' % (100 * lg / len(v)))
print('near-duplicate stems:'); [print('  ', n) for n in near]
print('ERRORS' if bad else 'no errors', *bad, sep='\n  '); sys.exit(bool(bad))
