#!/usr/bin/env python3
"""Costruisce il layout MCucco. Uso: python3 build.py"""
import sys, math, json, os
PACCO_V15 = os.environ.get('PACCO') == 'v15'   # v1.5: pad PAN+ tolto, PACCO+ al suo posto (in alto)
PACCO_V14 = os.environ.get('PACCO') == 'v14'   # v1.4: pad PACCO+ fuori dall'ingombro del CN3722
BSS_V16 = os.environ.get('BSS') == 'v16'       # v1.6: righe del BSS138 scambiate (HV sopra, LV sotto, come sul modulo)
from lib import *

B = Board()
def P(ref, value, name, x, y, fp, nets, rotation=0, mount=False):
    pads, silk = fp
    return B.add(Part(ref, value, name, x, y, rotation, pads, silk), nets, mount)

# ---- fori di fissaggio e divieti
for (x, y) in ((3.5, 3.5), (3.5, 46.5), (76.5, 3.5), (76.5, 46.5)):
    P('H%d' % (len(B.parts) + 1), 'M3', 'MountingHole', x, y, fp_hole(3.2), {}, mount=True)
    B.keepouts.append((x, y, 3.7))

# ---- moduli su strip femmina (posizioni fisse come nel disegno di disposizione)
P('X1', 'Digispark', 'Strip1x6', 9, 6.15, fp_hdr(6, False), {1: 'SDA5V', 2: 'P1_85', 4: 'SCL5V', 5: 'NODO_BATT'})
P('X2', 'DS3231', 'Strip1x6', 9, 30.15, fp_hdr(6, False, sq=(6,)), {1: 'GND', 2: '+5V', 3: 'SDA5V', 4: 'SCL5V'})
P('X5', 'INA219 0x41', 'Strip1x6', 21.15, 6, fp_hdr(6, True), {1: '+3V3', 2: 'GND', 3: 'SCL3V', 4: 'SDA3V', 5: 'VBATT', 6: 'CHG'})
P('X4', 'INA219 0x40', 'Strip1x6', 21.15, 13, fp_hdr(6, True), {1: '+3V3', 2: 'GND', 3: 'SCL3V', 4: 'SDA3V', 5: 'JS_A', 6: 'VBATT'})
P('X6', 'BME280', 'Strip1x4', 24.4, 20, fp_hdr(4, True), {1: '+3V3', 2: 'GND', 3: 'SCL3V', 4: 'SDA3V'})
_LV = {1: 'SDA3V', 2: 'SCL3V', 3: '+3V3', 4: 'GND'}
_HV = {1: 'SDA5V', 2: 'SCL5V', 3: '+5V', 4: 'GND'}
if BSS_V16:   # modulo visto dal lato componenti: fila HV in alto, fila LV in basso, pin 1 a sinistra
    P('X3A', 'BSS138 HV', 'Strip1x6', 20.1, 28.5, fp_hdr(6, True), _HV)
    P('X3B', 'BSS138 LV', 'Strip1x6', 20.1, 39.3, fp_hdr(6, True), _LV)
else:
    P('X3A', 'BSS138 LV', 'Strip1x6', 20.1, 28.5, fp_hdr(6, True), _LV)
    P('X3B', 'BSS138 HV', 'Strip1x6', 20.1, 39.3, fp_hdr(6, True), _HV)
P('J3', 'PI', 'Pad1x4', 26, 47.5, fp_hdr(4, True, pad=2.0, drill=1.1), {1: 'SCL_PI', 2: 'SDA_PI', 3: 'GND', 4: '+PI'})
P('U1', 'MINI560', 'Term2', 16.25, 45.25, fp_term2(), {1: '+5V', 2: 'GND'})
P('JS1', 'SW', 'Pad', 15.2, 17.8, fp_wirepad(2.0, 1.1), {1: 'JS_A'})
P('JS2', 'SW', 'Pad', 15.2, 20.34, fp_wirepad(2.0, 1.1), {1: 'MINI_IN'})
P('W1', 'MINI560_IN+', 'Pad', 18.9, 20.34, fp_wirepad(2.4, 1.3), {1: 'MINI_IN'})
if not PACCO_V15:
    P('W2', 'PAN+', 'Pad', 44.35, 3.95, fp_wirepad(3.2, 1.6), {1: 'PAN+'})
P('W3', 'VCC85', 'Pad', 14.2, 3.3, fp_wirepad(2.0, 1.1), {1: 'VCC85'})
P('W4', 'GND', 'Pad', 16.8, 3.3, fp_wirepad(2.0, 1.1), {1: 'GND'})
# CN3722: fori per i 4 fili rigidi (+ cavi)
P('X7A', 'BAT+', 'CNhole', 77.5, 21.2, ([(1, 0, 0, 3.0, 3.0, 'circle', 1.6, False)], []), {1: 'CHG'})
P('W5', 'PACCO+', 'Pad', *((44.35, 3.95) if PACCO_V15 else (47.4, 36.5) if PACCO_V14 else (77.5, 32.0)), fp_wirepad(3.2, 1.6), {1: 'VBATT'})
P('X7B', 'BAT-', 'CNslot', 77.5, 26.3, ([(1, 0, 0, 3.0, 3.6, 'oval', (1.6, 2.2), False)], []), {1: 'GND'})
P('X7C', 'IN+', 'CNhole', 55.5, 42.8, ([(1, 0, 0, 3.0, 3.0, 'circle', 1.6, False)], []), {1: 'PAN+'})
P('X7D', 'IN-', 'CNslot', 60.6, 42.8, ([(1, 0, 0, 3.6, 3.0, 'oval', (2.2, 1.6), False)], []), {1: 'GND'})

exec(open('placement.py').read())

# ---- larghezze piste
WID = {'VBATT': 1.0, 'PAN+': 1.0, 'CHG': 1.0, 'JS_A': 1.0, 'MINI_IN': 1.0,
       '+5V': 0.8, '+PI': 0.8, 'PI_RAW': 0.8, 'VCC85': 0.8, '+3V3': 0.4}
def width(n): return WID.get(n, 0.3)

# ---- via di massa per i pad SMD (il piano di massa e' sul lato inferiore)
log = []
for p in [p for p in B.pads() if p.smd and p.net == 'GND']:
    done = False
    for r in (1.6, 2.0, 2.4):
        for (dx, dy) in ((0, r), (0, -r), (r, 0), (-r, 0), (r, r), (-r, r), (r, -r), (-r, -r)):
            vx, vy = round((p.x + dx) * 4) / 4, round((p.y + dy) * 4) / 4
            vg = Point(vx, vy).buffer(VIA_D / 2)
            stub = LineString([(p.x, p.y), (vx, vy)]).buffer(0.2)
            bad = False
            for lay in (0, 1):
                obs = B.obstacles(lay, 'GND')
                if obs is not None and (obs.distance(vg) < CLR or (lay == 0 and obs.distance(stub) < CLR)): bad = True
            if not BOARD.buffer(-EDGE - 0.4).contains(vg): bad = True
            for (hx, hy, hr, _n) in B.holes():
                if math.hypot(hx - vx, hy - vy) - hr - VIA_DR / 2 < HOLE_GAP: bad = True
            for q in B.pads():
                if not q.npth and q.geom().distance(vg) < 0.3: bad = True
            if bad: continue
            B.vias.append(dict(net='GND', x=vx, y=vy))
            B.tracks.append(dict(net='GND', layer=0, pts=[(p.x, p.y), (vx, vy)], w=0.4))
            done = True; break
        if done: break
    if not done: log.append('GND via non piazzata per %s.%s' % (p.ref, p.num))

# ---- routing (reti larghe per prime)
order = ['VBATT', 'CHG', 'PAN+', 'JS_A', 'MINI_IN', '+5V', '+PI', 'PI_RAW', 'VCC85', '+3V3',
         'NODO_BATT', 'SDA5V', 'SCL5V', 'SDA3V', 'SCL3V', 'SDA_PI', 'SCL_PI', 'P1_85', 'BASE', 'COLL', 'GATE']
rest = [n for n in B.nets() if n not in order and n != 'GND']
failed = []
for n in order + rest:
    if n not in B.nets(): continue
    if not route_net(B, n, width(n), log): failed.append(n)

errs = B.drc()
print('RETI NON ROUTATE:', failed)
print('\n'.join(log))
print('DRC errori:', len(errs))
for e in errs[:40]: print('  ', e)
import pickle
pickle.dump(dict(tracks=B.tracks, vias=B.vias), open('routed.pkl', 'wb'))
pickle.dump(B, open('board.pkl','wb'))
