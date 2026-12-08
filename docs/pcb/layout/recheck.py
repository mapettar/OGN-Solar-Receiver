"""Rilegge mcucco-ogn.kicad_pcb (non i dati interni) e riverifica connettivita' e distanze."""
import re
from lib import *
from shapely.strtree import STRtree
from shapely.ops import unary_union

def parse(txt):
    tok = re.findall(r'"[^"]*"|\(|\)|[^\s()"]+', txt)
    pos = 0
    def rd():
        nonlocal pos
        t = tok[pos]; pos += 1
        if t == '(':
            lst = []
            while tok[pos] != ')': lst.append(rd())
            pos += 1
            return lst
        return t.strip('"')
    return rd()
tree = parse(open('mcucco-ogn.kicad_pcb').read())
pads, tracks, vias = [], [], []
for e in tree:
    if not isinstance(e, list): continue
    if e[0] == 'module':
        at = next(x for x in e if isinstance(x, list) and x[0] == 'at')
        mx, my = float(at[1]), float(at[2])
        ref = next(x for x in e if isinstance(x, list) and x[0] == 'fp_text' and x[1] == 'reference')[2]
        for p in e:
            if isinstance(p, list) and p[0] == 'pad':
                d = {k[0]: k for k in p if isinstance(k, list)}
                net = d['net'][2] if 'net' in d else None
                px, py = mx + float(d['at'][1]), my + float(d['at'][2])
                w, h = float(d['size'][1]), float(d['size'][2])
                shape = p[3]; smd = p[2] == 'smd'; npth = p[2] == 'np_thru_hole'
                pd = Pad(ref, p[1], px, py, w, h, 'rect' if smd else shape, None, smd, net, npth)
                pads.append(pd)
    elif e[0] == 'segment':
        d = {k[0]: k for k in e if isinstance(k, list)}
        tracks.append(dict(net=d['net'][1], layer=0 if d['layer'][1] == 'F.Cu' else 1,
                           pts=[(float(d['start'][1]), float(d['start'][2])), (float(d['end'][1]), float(d['end'][2]))], w=float(d['width'][1])))
    elif e[0] == 'via':
        d = {k[0]: k for k in e if isinstance(k, list)}
        vias.append(dict(net=d['net'][1], x=float(d['at'][1]), y=float(d['at'][2])))
names = {}
for e in tree:
    if isinstance(e, list) and e[0] == 'net': names[e[1]] = e[2]
print('riletti: pad', len(pads), 'segmenti', len(tracks), 'vie', len(vias))
class B2(Board): pass
B = B2()
B.parts = [type('P', (), {'pads': pads})()]
for t in tracks: t['net'] = names[t['net']]
for v in vias: v['net'] = names[v['net']]
B.tracks, B.vias = tracks, vias
B.keepouts = []
errs = B.drc()
print('DRC su file esportato:', len(errs)); [print('  ', x) for x in errs[:10]]
from verify import make_pour, connectivity
B.keepouts = [(3.5, 3.5, 3.7), (3.5, 46.5, 3.7), (76.5, 3.5, 3.7), (76.5, 46.5, 3.7)]
pour = make_pour(B)
bad = connectivity(B, pour)
print('Connettivita\' su file esportato:', bad if bad else 'tutte le reti connesse')
# elenco reti con pad (riepilogo per controllo manuale)
from collections import defaultdict
d = defaultdict(list)
for p in pads:
    if p.net: d[p.net].append('%s.%s' % (p.ref, p.num))
for n in sorted(d): print('%-10s %s' % (n, ' '.join(d[n])))
