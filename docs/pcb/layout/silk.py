"""Serigrafia: testi (x, y, testo, size, angolo)."""
import os
def build_silk(B):
    T = []
    def t(x, y, s, size=0.8, ang=0, fixed=False): T.append((x, y, s, size, ang, fixed))
    L = lambda s, size: 0.6 * size * len(s)      # lunghezza stimata del testo
    # --- Digispark e DS3231 (strisce verticali, etichette a destra)
    for i, s in enumerate(['P0 SDA', 'P1', 'P2', 'P3 SCL', 'P4', 'P5']):
        t(10.2 + L(s, 0.8) / 2, 6.15 + 2.54 * i, s)
    for i, s in enumerate(['GND', '5V', 'SDA', 'SCL', 'SQW', '32K']):
        t(10.2 + L(s, 0.8) / 2, 30.15 + 2.54 * i, s)
    t(9, 2.2, 'DIGISPARK', 0.9)
    t(9, 27.7, 'DS3231', 0.9)
    # --- INA e BME (etichette verticali sopra la fila)
    def row(x0, y, names, above=True, size=0.8):
        for i, s in enumerate(names):
            ln = L(s, size)
            cy = y - 1.5 - ln / 2 if above else y + 1.5 + ln / 2
            t(x0 + 2.54 * i, cy, s, size, 90)
    ina = ['Vcc', 'Gnd', 'Scl', 'Sda', 'Vin-', 'Vin+']
    row(21.15, 6, ina); row(21.15, 13, ina)
    t(27.5, 0.9, 'INA219 0x41 CARICA', 0.9)
    t(27.5, 7.4, 'INA219 0x40 BATT', 0.9)
    row(24.4, 20, ['VIN', 'GND', 'SCL', 'SDA'])
    t(28.2, 15.9, 'BME280', 0.9)
    if os.environ.get('BSS') == 'v16':
        row(20.1, 28.5, ['HV1', 'HV2', 'HV', 'GND', 'HV3', 'HV4'])
        row(20.1, 39.3, ['LV1', 'LV2', 'LV', 'GND', 'LV3', 'LV4'])
        t(26.5, 25.0, 'BSS138 (5V sopra)', 0.9)
        t(23.5, 34.0, 'BSS138 (3V3 sotto)', 0.9)
    else:
        row(20.1, 28.5, ['LV1', 'LV2', 'LV', 'GND', 'LV3', 'LV4'])
        row(20.1, 39.3, ['HV1', 'HV2', 'HV', 'GND', 'HV3', 'HV4'])
        t(26.5, 25.0, 'BSS138 (3V3 sopra)', 0.9)
        t(23.5, 34.0, 'BSS138 (5V sotto)', 0.9)
    # --- connettori e fili
    for i, s in enumerate(['SCL', 'SDA', 'GND', '+PI']):
        t(26 + 2.54 * i, 49.15, s, 0.7)
    t(45.0 + 0.6 * 0.8 * 48 / 2, 49.0, 'J3 PI: SCL=pin5 SDA=pin3 GND=pin6 +PI=pin2/4', 0.8)
    t(16.25, 48.0, '+5V', 0.8); t(19.75, 48.0, 'GND', 0.8)
    t(18.0, 41.3, 'MINI560 IN', 0.8)
    t(12.2, 19.1, 'SW', 0.8, 90)
    t(18.9, 22.6, 'MINI IN+', 0.8)
    t(44.35, 6.6, 'PACCO +' if os.environ.get('PACCO') == 'v15' else 'PAN +', 0.9)
    t(14.2, 1.4, '5V', 0.8); t(16.8, 1.4, 'GND', 0.8); t(15.5, 5.6, 'DIGISPARK', 0.7)
    
    t(72.6, 21.2, 'BAT+', 0.9); t(72.6, 26.3, 'BAT-', 0.9)
    if os.environ.get('PACCO') != 'v15':
        t(*((47.4, 33.6) if os.environ.get('PACCO') == 'v14' else (71.5, 32.0)), 'PACCO +', 0.9)
    t(55.5, 45.4, 'IN+', 0.9); t(60.6, 45.4, 'IN-', 0.9)
    t(64.0, 12.0, 'CN3722 HW-854 (sollevato)', 1.0)
    # --- THT saldati a mano
    [t(39.0 + (k - 1) * 1.27, 26.2, c, 0.8, 0, True) for k, c in enumerate('GIO')]; t(39.0, 21.9, 'U2 MCP1700', 0.8)
    [t(44.5 + (k - 1) * 1.27, 26.2, c, 0.8, 0, True) for k, c in enumerate('CBE')]; t(44.5, 21.9, 'Q2 BC547', 0.8)
    t(37.5, 31.0, '+', 1.0); t(37.5, 37.6, 'C1 100u', 0.8)
    t(52.0, 20.0, 'MCucco OGN Solar v1 IU6SVB', 1.0)
    # --- riferimenti SMD
    for pt in B.parts:
        if pt.name in ('R_0805', 'C_0805', 'D_SMA', 'Fuse_1812', 'SOT-23'):
            t(pt.x, pt.y - (2.0 if pt.name in ('D_SMA', 'Fuse_1812') else 1.7), pt.ref, 0.7)
    return avoid(B, T)

def avoid(B, T):
    """sposta i testi per non toccare pad, vie, bordo, altri testi (spirale max 2.5 mm)."""
    from shapely.geometry import box, Point
    from shapely import affinity
    import math
    from lib import BOARD, VIA_D
    obst = [p.geom().buffer(0.1) for p in B.pads() if not p.npth]
    obst += [Point(v['x'], v['y']).buffer(VIA_D / 2 + 0.1) for v in B.vias]
    obst += [Point(x, y).buffer(2.0) for (x, y) in ((3.5, 3.5), (3.5, 46.5), (76.5, 3.5), (76.5, 46.5))]
    inner = BOARD.buffer(-0.25)
    cand = [(0.0, 0.0)]
    for r in (0.4, 0.8, 1.2, 1.6, 2.0, 2.5):
        for k in range(8):
            a = math.radians(45 * k)
            cand.append((r * math.cos(a), r * math.sin(a)))
    placed, out, dropped = [], [], []
    for (x, y, s, size, ang, fixed) in T:
        L = 0.6 * size * len(s)
        done = False
        for dx, dy in (cand[:1] if fixed else cand):
            bb = box(x + dx - L / 2, y + dy - size / 2, x + dx + L / 2, y + dy + size / 2)
            if ang: bb = affinity.rotate(bb, ang, origin=(x + dx, y + dy))
            if not inner.contains(bb): continue
            if any(bb.intersects(o) for o in obst): continue
            if any(bb.buffer(0.05).intersects(o) for o in placed): continue
            placed.append(bb); out.append((x + dx, y + dy, s, size, ang, fixed)); done = True; break
        if not done: dropped.append(s)
    if dropped: print('silk non piazzati:', dropped)
    return out
