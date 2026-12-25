#!/usr/bin/env python3
"""Rebuild site/search.json (the "search any structure" index) from every scan's labels file.
Run from the repo root after adding or renaming structures or scans:  python3 tools/build_search.py
With --check it changes nothing and only says whether the index is up to date (tools/check.py uses this)."""
import json, os, sys
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
load = lambda n: json.load(open(os.path.join(SITE, n), encoding='utf-8'))
def build():
    cases = load('cases.json')
    return {'t': {c['id']: c['title'] for c in cases},
            's': [[o['name'], o['key'], c['id']] for c in cases for o in load(load(c['id'] + '_case.json')['labels']) if o['key'] != 'other']}
if __name__ == '__main__':
    new = build()
    if '--check' in sys.argv: sys.exit(0 if load('search.json') == new else 1)
    with open(os.path.join(SITE, 'search.json'), 'w', encoding='utf-8') as f: json.dump(new, f, ensure_ascii=False)
    print(len(new['s']), 'structures on', len(new['t']), 'scans')
