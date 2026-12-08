import pickle
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from lib import *
from silk import build_silk
B = pickle.load(open('board.pkl', 'rb'))
MM = 1 / 25.4
fig = plt.figure(figsize=(210 * MM, 297 * MM))            # A4 verticale
ox, oy = 65, 30                                            # origine scheda sul foglio (mm), scheda ruotata no
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(297, 0); ax.axis('off')
def X(x): return 15 + x            # margine sinistro 15 mm
def Y(y): return 40 + y
ax.add_patch(Rectangle((X(0), Y(0)), W, H, fill=False, ec='k', lw=1.0))
for t in B.tracks:
    if t['layer'] == 0:
        xs, ys = zip(*t['pts'])
        ax.plot([X(a) for a in xs], [Y(b) for b in ys], color='#888', lw=t['w'] * 72 / 25.4, solid_capstyle='round')
for p in B.pads():
    if p.npth: continue
    g = p.geom()
    ax.add_patch(MPoly([(X(a), Y(b)) for a, b in g.exterior.coords], fc='#ddd', ec='k', lw=0.4))
for p in B.pads():
    if p.drill:
        if isinstance(p.drill, tuple):
            w, h = p.drill
            ax.add_patch(Rectangle((X(p.x - w / 2), Y(p.y - h / 2)), w, h, fc='w', ec='k', lw=0.5))
        else:
            ax.add_patch(Circle((X(p.x), Y(p.y)), p.drill / 2, fc='w', ec='k', lw=0.5))
for (x, y, s, size, ang, _f) in build_silk(B):
    ax.text(X(x), Y(y), s, fontsize=size * 2.1, ha='center', va='center', rotation=-ang if ang else 0, color='#222')
# righello di controllo: 50 mm e 80 mm
ax.plot([X(0), X(50)], [Y(56), Y(56)], 'k', lw=1.2)
for i in range(0, 51, 10):
    ax.plot([X(i), X(i)], [Y(55), Y(57)], 'k', lw=1.0)
ax.text(X(0), Y(60), 'Controllo scala: questo righello deve misurare esattamente 50 mm. Stampare al 100% (non "adatta alla pagina").', fontsize=7)
ax.text(X(0), Y(-6), 'MCucco OGN Solar - stampa 1:1 (80x50 mm) - provare moduli sui fori', fontsize=9)
fig.savefig('stampa-1a1.pdf')
print('ok')
