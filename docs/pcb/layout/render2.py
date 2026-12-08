import pickle
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from shapely.geometry import box
from shapely import affinity
from lib import *
from silk import build_silk
from verify import make_pour
B = pickle.load(open('board.pkl', 'rb'))
T = build_silk(B)
# collisioni testo-pad
padg = [(p.geom(), '%s.%s' % (p.ref, p.num)) for p in B.pads() if not p.npth]
viag = [(Point(v['x'], v['y']).buffer(VIA_D / 2), 'via') for v in B.vias]
coll = []
for (x, y, s, size, ang, _f) in T:
    L = 0.6 * size * len(s)
    bb = box(x - L / 2, y - size / 2, x + L / 2, y + size / 2)
    if ang: bb = affinity.rotate(bb, ang, origin=(x, y))
    for g, n in padg + viag:
        if bb.intersects(g): coll.append((s, n))
    hole = [(3.5, 3.5), (3.5, 46.5), (76.5, 3.5), (76.5, 46.5)]
    if not BOARD.buffer(-0.2).contains(bb): coll.append((s, 'BORDO'))
print('collisioni silk:', coll)
fig, ax = plt.subplots(figsize=(20, 12.5), dpi=100)
ax.set_xlim(-2, 82); ax.set_ylim(52, -2); ax.set_aspect('equal'); ax.axis('off')
ax.add_patch(Rectangle((0, 0), W, H, fc='#1b4d2b', ec='#ffee88', lw=2))
pour = make_pour(B)
for pg in pour:
    ax.add_patch(MPoly(list(pg.exterior.coords), fc='#3b6fd4', ec='none', alpha=0.18))
    for r in pg.interiors:
        ax.add_patch(MPoly(list(r.coords), fc='#1b4d2b', ec='none'))
for t in B.tracks:
    xs, ys = zip(*t['pts'])
    col = '#d4533b' if t['layer'] == 0 else '#4a7fe0'
    ax.plot(xs, ys, color=col, lw=t['w'] * 20 * 72 / 25.4 * 0.0 + t['w'] * 20 * 0.72 * 1.0, solid_capstyle='round', alpha=0.9 if t['layer'] == 0 else 0.5, zorder=2 if t['layer'] == 0 else 1)
for p in B.pads():
    if p.npth: continue
    g = p.geom()
    ax.add_patch(MPoly(list(g.exterior.coords), fc='#e8cc70', ec='none', zorder=3))
for v in B.vias:
    ax.add_patch(Circle((v['x'], v['y']), VIA_D / 2, fc='#d0d0d0', ec='k', lw=0.4, zorder=4))
    ax.add_patch(Circle((v['x'], v['y']), VIA_DR / 2, fc='#222', zorder=5))
for p in B.pads():
    if p.drill:
        d = p.drill if not isinstance(p.drill, tuple) else min(p.drill)
        if isinstance(p.drill, tuple):
            w, h = p.drill
            ax.add_patch(Rectangle((p.x - w / 2, p.y - h / 2), w, h, fc='#111', zorder=5))
        else:
            ax.add_patch(Circle((p.x, p.y), d / 2, fc='#111', zorder=5))
for pt in B.parts:
    for (a, b, c, d) in pt.silk: ax.plot([a, c], [b, d], color='white', lw=1.0, zorder=6)
for (x, y, s, size, ang, _f) in T:
    ax.text(x, y, s, color='white', fontsize=size * 9.2, ha='center', va='center', rotation=-ang if ang else 0, zorder=7)
ax.set_title('MCucco OGN Solar - layout v1 (vista dall\'alto; rosso=top, blu=bottom+massa)', fontsize=14)
fig.savefig('layout-preview.png', bbox_inches='tight')
