import pickle
from lib import *
from shapely.strtree import STRtree
from shapely.ops import unary_union

def make_pour(B):
    """piano di massa sul lato inferiore: scheda - rame di altre reti (0.3) - fori di fissaggio"""
    inner = BOARD.buffer(-0.5)
    cut = []
    for g, n, d in B.copper(1):
        if n != 'GND': cut.append(g.buffer(0.30))
    for (x, y, r) in B.keepouts:
        cut.append(Point(x, y).buffer(2.2))
    # le fori NPTH
    fill = inner.difference(unary_union(cut))
    polys = list(fill.geoms) if hasattr(fill, 'geoms') else [fill]
    gnd = [g for g, n, d in B.copper(1) if n == 'GND']
    keep = [p for p in polys if p.area > 0.5 and any(p.intersects(g) for g in gnd)]
    return keep

def connectivity(B, pour):
    items = []   # (layer, geom, net, desc, key)
    for layer in (0, 1):
        for g, n, d in B.copper(layer):
            items.append((layer, g, n, d))
    for k, pg in enumerate(pour):
        items.append((1, pg, 'GND', 'pour%d' % k))
    parent = list(range(len(items)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b): parent[find(a)] = find(b)
    for layer in (0, 1):
        idx = [i for i, it in enumerate(items) if it[0] == layer]
        geoms = [items[i][1] for i in idx]
        tree = STRtree(geoms)
        for a, i in enumerate(idx):
            for b in tree.query(geoms[a]):
                j = idx[b]
                if j <= i: continue
                if items[i][2] == items[j][2] and not (isinstance(items[i][2], tuple)) and items[i][1].intersects(items[j][1]):
                    union(i, j)
    # collegamento tra strati: pad THT e via (stessa descrizione/posizione)
    link = {}
    for i, it in enumerate(items):
        d = it[3]
        if d.startswith('pad') or d.startswith('via'):
            key = (d, round(it[1].centroid.x, 2), round(it[1].centroid.y, 2))
            if key in link: union(i, link[key])
            else: link[key] = i
    bad = []
    for net in B.nets():
        pads = [i for i, it in enumerate(items) if it[3].startswith('pad') and it[2] == net]
        roots = {find(i) for i in pads}
        if len(roots) > 1:
            bad.append((net, len(roots), [items[i][3] for i in pads]))
    return bad

if __name__ == '__main__':
    B = pickle.load(open('board.pkl', 'rb'))
    pour = make_pour(B)
    print('aree di massa:', len(pour), [round(p.area, 1) for p in pour])
    bad = connectivity(B, pour)
    print('RETI NON CONNESSE:', bad if bad else 'nessuna')
