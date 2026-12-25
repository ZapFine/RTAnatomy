"""Shared by the MCQ builders. Questions are written with the right answer first; add() spreads the answers evenly over
positions 1 to 5, gives each an id (prefix + number) and writes them to site/mcq.json.
A question that already has its id in the file is replaced in place, so a builder can be edited and run again.
Never renumber: to drop a question set its entry to None, so the ids after it stay the same."""
import json, os, random
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'site', 'mcq.json')
def add(module, prefix, Q, clinical=False, start=1):
    M = json.load(open(P)); at = {q['id']: i for i, q in enumerate(M) if q.get('id')}
    rng = random.Random(prefix); deck = []
    while len(deck) < len(Q): b = list(range(5)); rng.shuffle(b); deck += b
    n = 0
    for i, row in enumerate(Q):
        qid = '%s%02d' % (prefix, i + start)
        if row is None:
            if qid in at: M[at[qid]] = None
            continue
        case, key, region, label, stem, opts, explain = row; a = deck[i]
        wrong = opts[1:]; rng.shuffle(wrong); o = {'key': key, 'stem': stem, 'opts': wrong[:a] + [opts[0]] + wrong[a:], 'a': a,
            'explain': explain + (' Needs consultant check.' if clinical else ''), 'case': case}
        if clinical: o['set'] = 'clinical'
        o.update(id=qid, m=module, region=region, label=label); n += 1
        if qid in at: M[at[qid]] = o
        else: M.append(o)
    M = [q for q in M if q is not None]
    json.dump(M, open(P, 'w'), indent=0, ensure_ascii=False); print(module, prefix, n, 'questions; file now', len(M))
