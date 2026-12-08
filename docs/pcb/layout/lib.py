"""Libreria layout MCucco: footprint, router, DRC, export KiCad 5.1 (.kicad_pcb)."""
import math, heapq
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
import shapely

W, H = 80.0, 50.0
CLR = 0.20          # distanza minima rame-rame
EDGE = 0.50         # rame - bordo scheda
VIA_D, VIA_DR = 0.8, 0.4
HOLE_GAP = 0.40     # distanza minima bordo-bordo tra fori
G = 0.25            # passo griglia router
NX, NY = int(round(W / G)) + 1, int(round(H / G)) + 1
GX, GY = np.meshgrid(np.arange(NX) * G, np.arange(NY) * G)
BOARD = box(0, 0, W, H)

def rot(x, y, a):
    a %= 360
    return {0: (x, y), 90: (-y, x), 180: (-x, -y), 270: (y, -x)}[a]

class Pad:
    def __init__(s, ref, num, x, y, w, h, shape, drill=None, smd=False, net=None, npth=False):
        s.ref, s.num, s.x, s.y, s.w, s.h = ref, num, x, y, w, h
        s.shape, s.drill, s.smd, s.net, s.npth = shape, drill, smd, net, npth
    def geom(s):
        if s.shape == 'circle':
            return Point(s.x, s.y).buffer(s.w / 2, 16)
        if s.shape == 'rect':
            return box(s.x - s.w / 2, s.y - s.h / 2, s.x + s.w / 2, s.y + s.h / 2)
        if s.w >= s.h:   # oval orizzontale
            d = (s.w - s.h) / 2
            return LineString([(s.x - d, s.y), (s.x + d, s.y)]).buffer(s.h / 2, 16)
        d = (s.h - s.w) / 2
        return LineString([(s.x, s.y - d), (s.x, s.y + d)]).buffer(s.w / 2, 16)
    def on(s, layer):          # 0=top 1=bottom
        return (not s.smd) or layer == 0

class Part:
    def __init__(s, ref, value, name, x, y, rotation, pads, silk):
        s.ref, s.value, s.name = ref, value, name
        s.x, s.y = x, y
        s.pads, s.silk = [], []
        for (num, px, py, w, h, shape, drill, smd) in pads:
            rx, ry = rot(px, py, rotation)
            if rotation in (90, 270):
                w, h = h, w
                if isinstance(drill, tuple): drill = (drill[1], drill[0])
            s.pads.append(Pad(ref, num, x + rx, y + ry, w, h, shape, drill, smd))
        for (x1, y1, x2, y2) in silk:
            a = rot(x1, y1, rotation); b = rot(x2, y2, rotation)
            s.silk.append((x + a[0], y + a[1], x + b[0], y + b[1]))
    def pad(s, num):
        for p in s.pads:
            if p.num == num: return p
        raise KeyError((s.ref, num))

# ------------------------------------------------------------ footprint
def circle_pts(cx, cy, r, a0=0, a1=360, step=15):
    pts, a = [], a0
    while a < a1 + 1e-9:
        pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
        a += step
    return pts

def polyline(pts, close=False):
    out = [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1)]
    if close: out.append((pts[-1][0], pts[-1][1], pts[0][0], pts[0][1]))
    return out

def fp_hdr(n, horiz, pad=1.8, drill=1.0, sq=(1,)):
    p = []
    for i in range(n):
        x, y = (i * 2.54, 0) if horiz else (0, i * 2.54)
        p.append((i + 1, x, y, pad, pad, 'rect' if (i + 1) in sq else 'circle', drill, False))
    return p, []

def fp_hdr2(n, horiz, first, pad=1.8, drill=1.0, sq=()):
    p, s = fp_hdr(n, horiz, pad, drill, sq)
    return [(num + first - 1,) + t[1:] for num, *t in [(q[0],) + q[1:] for q in p]], s

def fp_r0805():
    return [(1, -0.9125, 0, 1.025, 1.4, 'rect', None, True),
            (2, 0.9125, 0, 1.025, 1.4, 'rect', None, True)], []

def fp_sma():
    p = [(1, -2.0, 0, 1.8, 2.5, 'rect', None, True), (2, 2.0, 0, 1.8, 2.5, 'rect', None, True)]
    s = [(-2.9, -1.6, 2.9, -1.6), (-2.9, 1.6, 2.9, 1.6), (-3.0, -1.6, -3.0, 1.6), (-3.2, -1.6, -3.2, 1.6)]
    return p, s

def fp_1812():
    p = [(1, -2.15, 0, 1.8, 3.4, 'rect', None, True), (2, 2.15, 0, 1.8, 3.4, 'rect', None, True)]
    s = [(-3.2, -1.9, 3.2, -1.9), (-3.2, 1.9, 3.2, 1.9)]
    return p, s

def fp_sot23():
    p = [(1, -1.0, -0.95, 1.0, 0.7, 'rect', None, True),
         (2, -1.0, 0.95, 1.0, 0.7, 'rect', None, True),
         (3, 1.0, 0, 1.0, 0.7, 'rect', None, True)]
    s = [(-0.65, -1.7, 0.65, -1.7), (-0.65, 1.7, 0.65, 1.7), (-1.9, -1.7, -1.9, -0.3)]
    return p, s

def fp_to92():
    # piedini 1.27 mm, lato piatto verso il basso (+y): vista dal lato piatto 1-2-3 da sinistra a destra
    p = [(i + 1, (i - 1) * 1.27, 0, 1.05, 1.5, 'oval', 0.75, False) for i in range(3)]
    pts = circle_pts(0, 0, 2.3, 140.0, 400.0, 10)
    s = polyline(pts + [pts[0]])
    return p, s

def fp_radial():
    p = [(1, 0, 0, 1.8, 1.8, 'rect', 0.9, False), (2, 2.5, 0, 1.8, 1.8, 'circle', 0.9, False)]
    s = polyline(circle_pts(1.25, 0, 2.9, 0, 360, 15))
    return p, s

def fp_term2():
    return [(1, 0, 0, 2.6, 2.6, 'rect', 1.3, False), (2, 3.5, 0, 2.6, 2.6, 'circle', 1.3, False)], []

def fp_wirepad(d=2.2, drill=1.2):
    return [(1, 0, 0, d, d, 'circle', drill, False)], []

def fp_hole(d=3.2):
    return [(1, 0, 0, d, d, 'circle', d, False)], []

# ------------------------------------------------------------ DRC / geometria
def pad_layers(p): return (0,) if p.smd else (0, 1)

class Board:
    def __init__(s):
        s.parts, s.tracks, s.vias, s.keepouts, s.texts = [], [], [], [], []
        s.hole_pads = []
    def add(s, part, nets, mount=False):
        for p in part.pads:
            p.net = nets.get(p.num)
            p.npth = mount
        s.parts.append(part)
        return part
    def pads(s):
        return [p for pt in s.parts for p in pt.pads]
    def netpads(s, net):
        return [p for p in s.pads() if p.net == net and not p.npth]
    def nets(s):
        n = sorted({p.net for p in s.pads() if p.net})
        return n

    # geometrie per strato, con rete
    def copper(s, layer):
        items = []
        for i, p in enumerate(s.pads()):
            if p.npth: continue
            if p.on(layer):
                items.append((p.geom(), p.net if p.net else ('NC', i), 'pad %s.%s' % (p.ref, p.num)))
        for t in s.tracks:
            if t['layer'] == layer and len(t['pts']) > 1:
                items.append((LineString(t['pts']).buffer(t['w'] / 2, 8), t['net'], 'track %s' % t['net']))
        for v in s.vias:
            items.append((Point(v['x'], v['y']).buffer(VIA_D / 2, 12), v['net'], 'via %s' % v['net']))
        return items

    def obstacles(s, layer, net):
        gs = [g for g, n, _ in s.copper(layer) if n != net]
        for (x, y, r) in s.keepouts:
            gs.append(Point(x, y).buffer(r, 24))
        return unary_union(gs) if gs else None

    def holes(s):
        """(x, y, raggio_foro) di pad THT e via"""
        out = []
        for p in s.pads():
            if p.drill:
                d = max(p.drill) if isinstance(p.drill, tuple) else p.drill
                out.append((p.x, p.y, d / 2, '%s.%s' % (p.ref, p.num)))
        for v in s.vias:
            out.append((v['x'], v['y'], VIA_DR / 2, 'via %s' % v['net']))
        return out

    def drc(s):
        from shapely.strtree import STRtree
        errs = []
        for layer in (0, 1):
            items = s.copper(layer)
            geoms = [g for g, _, _ in items]
            tree = STRtree(geoms)
            for i, (g, n, d) in enumerate(items):
                for j in tree.query(g.buffer(CLR)):
                    if j <= i: continue
                    g2, n2, d2 = items[j]
                    if n == n2: continue
                    dist = g.distance(g2)
                    if dist < CLR - 1e-3:
                        errs.append('L%d %s <-> %s dist %.3f' % (layer, d, d2, dist))
            for g, n, d in items:
                inner = BOARD.buffer(-EDGE + 1e-3)
                if not inner.contains(g):
                    errs.append('L%d %s troppo vicino al bordo' % (layer, d))
            for (x, y, r) in s.keepouts:
                kp = Point(x, y).buffer(r)
                for g, n, d in items:
                    if g.intersects(kp):
                        errs.append('L%d %s dentro il divieto foro %.1f,%.1f' % (layer, d, x, y))
        hs = s.holes()
        for i in range(len(hs)):
            for j in range(i + 1, len(hs)):
                a, b = hs[i], hs[j]
                d = math.hypot(a[0] - b[0], a[1] - b[1]) - a[2] - b[2]
                if d < HOLE_GAP - 1e-3:
                    errs.append('foro-foro %s <-> %s: %.3f mm (min %.1f)' % (a[3], b[3], d, HOLE_GAP))
        return errs

# ------------------------------------------------------------ router
WIDTH = {}   # net -> larghezza

def node_xy(i, j): return i * G, j * G

def mask_for(board, net, w, layer):
    obs = board.obstacles(layer, net)
    blk = ~shapely.contains_xy(BOARD.buffer(-(EDGE + w / 2)), GX, GY)
    if obs is not None and not obs.is_empty:
        blk |= shapely.contains_xy(obs.buffer(w / 2 + CLR), GX, GY)
    return blk

def pad_nodes(board, pad, blk):
    """nodi griglia liberi vicini al centro del pad: [(layer,i,j)]"""
    g = pad.geom()
    i0, j0 = int(round(pad.x / G)), int(round(pad.y / G))
    cands = []
    for di in range(-6, 7):
        for dj in range(-6, 7):
            i, j = i0 + di, j0 + dj
            if not (0 <= i < NX and 0 <= j < NY): continue
            x, y = node_xy(i, j)
            inside = g.contains(Point(x, y))
            d = math.hypot(x - pad.x, y - pad.y)
            cands.append((0 if inside else 1, d, i, j))
    cands.sort()
    out = []
    for lay in pad_layers(pad):
        k = 0
        for ins, d, i, j in cands:
            if not blk[lay][j, i]:
                out.append((lay, i, j)); k += 1
                if k >= 3: break
    return out

def astar(starts, goals, blk, vblk, via_cost=14.0, turn=2.0):
    gi = [g[1] for g in goals]; gj = [g[2] for g in goals]
    gset = set(goals)
    imin, imax, jmin, jmax = min(gi), max(gi), min(gj), max(gj)
    def h(i, j):
        return max(imin - i, 0, i - imax) + max(jmin - j, 0, j - jmax)
    heap, best, parent = [], {}, {}
    for s in starts:
        key = (s[0], s[1], s[2], -1)
        best[key] = 0.0
        heapq.heappush(heap, (h(s[1], s[2]), 0.0, key))
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    while heap:
        f, c, key = heapq.heappop(heap)
        if c > best.get(key, 1e18) + 1e-9: continue
        l, i, j, d = key
        if (l, i, j) in gset:
            path = [(l, i, j)]
            k = key
            while k in parent:
                k = parent[k]
                path.append((k[0], k[1], k[2]))
            return path[::-1]
        for nd, (di, dj) in enumerate(dirs):
            ni, nj = i + di, j + dj
            if not (0 <= ni < NX and 0 <= nj < NY): continue
            if blk[l][nj, ni]: continue
            nc = c + 1.0 + (turn if (d != -1 and d != nd) else 0.0)
            nk = (l, ni, nj, nd)
            if nc < best.get(nk, 1e18):
                best[nk] = nc; parent[nk] = key
                heapq.heappush(heap, (nc + h(ni, nj), nc, nk))
        # via
        ol = 1 - l
        if not vblk[0][j, i] and not vblk[1][j, i] and not blk[ol][j, i]:
            nk = (ol, i, j, d)
            nc = c + via_cost
            if nc < best.get(nk, 1e18):
                best[nk] = nc; parent[nk] = key
                heapq.heappush(heap, (nc + h(i, j), nc, nk))
    return None

def simplify(path):
    """path [(l,i,j)] -> segmenti per strato [(layer,[(x,y)..])], vie [(x,y)]"""
    runs, vias = [], []
    cur = [path[0]]
    for a, b in zip(path, path[1:]):
        if a[0] != b[0]:
            runs.append(cur); cur = [b]
            vias.append(node_xy(a[1], a[2]))
        else:
            cur.append(b)
    runs.append(cur)
    out = []
    for r in runs:
        pts = [node_xy(n[1], n[2]) for n in r]
        sp = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = pts[k - 1], pts[k], pts[k + 1]
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9:
                sp.append(b)
        sp.append(pts[-1])
        out.append((r[0][0], sp))
    return out, vias

def route_net(board, net, w, log):
    pads = board.netpads(net)
    if len(pads) < 2: return True
    blk = [mask_for(board, net, w, l) for l in (0, 1)]
    vblk = [mask_for(board, net, VIA_D, l) for l in (0, 1)]
    hc = unary_union([Point(x, y).buffer(r + VIA_DR / 2 + HOLE_GAP) for (x, y, r, _) in board.holes()])
    hm = shapely.contains_xy(hc, GX, GY)
    vblk = [vblk[0] | hm, vblk[1] | hm]
    pn = {id(p): pad_nodes(board, p, blk) for p in pads}
    # ordina: parte dal pad piu' a sinistra/alto
    tree = [pads[0]]
    remaining = pads[1:]
    tree_nodes = list(pn[id(pads[0])])
    ok = True
    stubbed = set()
    while remaining:
        goals = []
        for p in remaining: goals += pn[id(p)]
        if not goals or not tree_nodes:
            log.append('  %s: pad senza nodo libero (%s)' % (net, [(p.ref, p.num) for p in remaining]))
            return False
        path = astar(tree_nodes, goals, blk, vblk)
        if path is None:
            log.append('  %s: NESSUN PERCORSO verso %s' % (net, [(p.ref, p.num) for p in remaining]))
            return False
        end = path[-1]
        for p in tree:
            if id(p) not in stubbed and path[0] in pn[id(p)]:
                x0, y0 = node_xy(path[0][1], path[0][2])
                if math.hypot(x0 - p.x, y0 - p.y) > 1e-6:
                    board.tracks.append(dict(net=net, layer=path[0][0], pts=[(p.x, p.y), (x0, y0)], w=w))
                stubbed.add(id(p))
        hit = None
        for p in remaining:
            if end in pn[id(p)]: hit = p; break
        runs, vias = simplify(path)
        first = path[0]
        for (lay, pts) in runs:
            board.tracks.append(dict(net=net, layer=lay, pts=pts, w=w))
        for (x, y) in vias:
            board.vias.append(dict(net=net, x=x, y=y))
        # stub dal centro dei pad (partenza gia' in tree: gestito all'inizio; arrivo qui)
        x, y = node_xy(end[1], end[2])
        if math.hypot(x - hit.x, y - hit.y) > 1e-6:
            board.tracks.append(dict(net=net, layer=end[0], pts=[(x, y), (hit.x, hit.y)], w=w))
        tree.append(hit); remaining.remove(hit)
        tree_nodes += pn[id(hit)]
        tree_nodes += [(l, i, j) for (l, i, j) in path]
        # aggiorna: i nuovi tratti non vanno nei blocchi della stessa rete
    # stub per il primo pad (partenza)
    return ok

def add_pad_stubs(board, net, w):
    """collega il centro di ogni pad al primo nodo di pista che lo tocca (se la pista non parte dal centro)"""
    pass
