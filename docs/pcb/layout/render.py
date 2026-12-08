import pickle, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from lib import *
B = pickle.load(open('board.pkl', 'rb'))
def draw(layers, fname, title):
    fig, ax = plt.subplots(figsize=(16, 10), dpi=100)
    ax.set_xlim(-2, 82); ax.set_ylim(52, -2); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((0, 0), W, H, fc='#1b4d2b', ec='#ffee88', lw=2))
    cols = {0: '#d4533b', 1: '#3b6fd4'}
    for lay in layers:
        for t in B.tracks:
            if t['layer'] == lay:
                xs, ys = zip(*t['pts'])
                ax.plot(xs, ys, color=cols[lay], lw=t['w'] * 100 * 72 / 1000 * 0.62 * 10 / 10, solid_capstyle='round', alpha=0.9 if lay == layers[0] else 0.55)
        for p in B.pads():
            if p.npth or not p.on(lay): continue
            g = p.geom()
            ax.add_patch(MPoly(list(g.exterior.coords), fc='#e0c060' if lay == 0 else '#8aa8e0', ec='none', alpha=0.95))
    for v in B.vias:
        ax.add_patch(Circle((v['x'], v['y']), VIA_D / 2, fc='#cccccc', ec='k', lw=0.4))
        ax.add_patch(Circle((v['x'], v['y']), VIA_DR / 2, fc='#222'))
    for p in B.pads():
        if p.drill:
            d = p.drill if not isinstance(p.drill, tuple) else min(p.drill)
            ax.add_patch(Circle((p.x, p.y), d / 2, fc='#111'))
    ax.set_title(title, color='k')
    fig.savefig(fname, bbox_inches='tight')
draw([0], 'top.png', 'TOP')
draw([1], 'bottom.png', 'BOTTOM')
