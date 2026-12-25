# run inside build.py: carotid arteries traced slice by slice by brightness (arteries about 380 HU, veins about 240 HU)
import sys; sys.path.insert(0, '/root/wi/py'); import track
def paint(res, zs, key, gmm=1, thr=190):
    m = np.zeros(ct.shape, bool)
    for z in zs:
        if z in res: m[:, :, z] = ndi.binary_dilation(res[z][0], iterations=gmm) & (ct[:, :, z] > thr)
    m &= ~np.isin(out, [META['internal_jugular_vein_right']['id'], META['internal_jugular_vein_left']['id']]) | ndi.binary_erosion(m); m = smooth(m, 0.5); out[m] = META[key]['id']; done.add(key); print(key, int(m.sum()))
for s, (p, bif, pe, ze) in {'right': ((146, 181), 163, (138, 162), 174), 'left': ((218, 183), 151, (223, 156), 164)}.items():
    for a in ('common_carotid_artery_', 'internal_carotid_artery_'): out[out == META[a + s]['id']] = 0
    dn = track.run(p, 240, 60, -1); up = track.run(p, 240, 300, 1); r = {**dn, **up}
    paint(r, [z for z in r if z > bif], 'internal_carotid_artery_' + s); paint(r, [z for z in r if z <= bif], 'common_carotid_artery_' + s)
    META['external_carotid_artery_' + s] = dict(id=112 + (s == 'left'), key='external_carotid_artery_' + s, name=s.capitalize() + ' external carotid artery', cat='Vessels', tier='sup')
    e = {**track.run(pe, ze, bif, -1), **track.run(pe, ze, 236, 1)}
    print('eca', s, [(z, int(m.sum()), *q.round().astype(int)) for z, (m, q) in sorted(e.items())[::5]])
    top = min([z for z, (m, q) in e.items() if z > ze and m.sum() < 14] + [999]); e = {z: v for z, v in e.items() if z < top}   # stop where the trunk gets too thin to follow
    e = {z: v for z, v in e.items() if z not in r or not (v[0] & r[z][0]).any()}; paint(e, e, 'external_carotid_artery_' + s)
# arteries at the root of the neck keep the software's outline where the tracks run into them
for k in ['brachiocephalic_trunk', 'subclavian_artery_right', 'subclavian_artery_left']: out[smooth(lcc(T == ti[k]), 0.6)] = META[k]['id']
