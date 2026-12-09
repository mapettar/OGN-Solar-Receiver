"""Texture della faccia superiore del PCB v1.3 (80x50 mm) per render3d.py."""
import pickle
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from lib import *
from silk import build_silk
B = pickle.load(open('board.pkl', 'rb'))
T = build_silk(B)
fig = plt.figure(figsize=(16, 10), dpi=150)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 80); ax.set_ylim(50, 0); ax.axis('off')
ax.add_patch(Rectangle((0, 0), 80, 50, fc='#1f6a3a', ec='none'))
for t in B.tracks:
    if t['layer'] != 0: continue
    xs, ys = zip(*t['pts'])
    ax.plot(xs, ys, color='#2f8a4e', lw=t['w'] * 30 * 72 / 150 * 1.0, solid_capstyle='round', zorder=2)
for p in B.pads():
    if p.npth: continue
    g = p.geom()
    ax.add_patch(MPoly(list(g.exterior.coords), fc='#d9d2c0', ec='none', zorder=3))
for v in B.vias:
    ax.add_patch(Circle((v['x'], v['y']), VIA_D / 2, fc='#2f8a4e', ec='none', zorder=3))
for p in B.pads():
    if p.drill:
        if isinstance(p.drill, tuple):
            w, h = p.drill
            ax.add_patch(Rectangle((p.x - w / 2, p.y - h / 2), w, h, fc='#101010', zorder=5))
        else:
            ax.add_patch(Circle((p.x, p.y), p.drill / 2, fc='#101010', zorder=5))
for (x, y, s, size, ang, _f) in T:
    ax.text(x, y, s, color='white', fontsize=size * 7.8, ha='center', va='center', rotation=-ang if ang else 0, zorder=7)
for pt in B.parts:
    for (a, b, c, d) in pt.silk: ax.plot([a, c], [b, d], color='white', lw=0.9, zorder=6)
fig.savefig('texture3d.png', dpi=150)
print('ok')
