"""Vista 3D (ortogonale, painter's algorithm) del PCB v1.3 con i componenti montati.
Uso: python3 render3d.py  ->  pcb3d-vista1.png, pcb3d-vista2.png (quote dei moduli indicative)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib

TEX = np.asarray(Image.open('texture3d.png').convert('RGB'))
TH, TW = TEX.shape[:2]
ZB = 1.6                       # spessore PCB
FONT = ImageFont.truetype(matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans.ttf', 30)
FONTB = ImageFont.truetype(matplotlib.get_data_path() + '/fonts/ttf/DejaVuSans-Bold.ttf', 34)

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- geometria
prims = []      # {'faces': [(pts, normal, rgb)], 'c': (x,y,z)}
def W(x, y, z): return (x - 40.0, 25.0 - y, z)

def box(cx, cy, dx, dy, z0, z1, color, band=None):
    """parallelepipedo centrato in (cx,cy) in coordinate scheda (y verso il basso)."""
    x0, x1 = cx - dx / 2, cx + dx / 2
    y0, y1 = cy - dy / 2, cy + dy / 2
    a, b = W(x0, y0, 0)[:2], W(x1, y1, 0)[:2]
    X0, X1 = min(a[0], b[0]), max(a[0], b[0]); Y0, Y1 = min(a[1], b[1]), max(a[1], b[1])
    c = hexrgb(color)
    f = [
        ([(X0, Y0, z1), (X1, Y0, z1), (X1, Y1, z1), (X0, Y1, z1)], (0, 0, 1), c),
        ([(X0, Y0, z0), (X1, Y0, z0), (X1, Y0, z1), (X0, Y0, z1)], (0, -1, 0), c),
        ([(X1, Y0, z0), (X1, Y1, z0), (X1, Y1, z1), (X1, Y0, z1)], (1, 0, 0), c),
        ([(X1, Y1, z0), (X0, Y1, z0), (X0, Y1, z1), (X1, Y1, z1)], (0, 1, 0), c),
        ([(X0, Y1, z0), (X0, Y0, z0), (X0, Y0, z1), (X0, Y1, z1)], (-1, 0, 0), c),
    ]
    prims.append({'faces': f, 'c': ((X0 + X1) / 2, (Y0 + Y1) / 2, (z0 + z1) / 2)})
    if band:   # fascia del catodo (lato sinistro, spessore band mm)
        bx0, bx1 = X0 + 0.0, X0 + band
        cb = hexrgb('#c8c8c8')
        fb = [
            ([(bx0, Y0, z1 + .01), (bx1, Y0, z1 + .01), (bx1, Y1, z1 + .01), (bx0, Y1, z1 + .01)], (0, 0, 1), cb),
            ([(bx0, Y0, z0), (bx1, Y0, z0), (bx1, Y0, z1), (bx0, Y0, z1)], (0, -1, 0), cb),
            ([(bx1, Y1, z0), (bx0, Y1, z0), (bx0, Y1, z1), (bx1, Y1, z1)], (0, 1, 0), cb),
        ]
        prims.append({'faces': fb, 'c': ((bx0 + bx1) / 2, (Y0 + Y1) / 2, z1 + .01)})

def cyl(cx, cy, d, z0, z1, color, top='#bbbbbb', n=20):
    X, Y, _ = W(cx, cy, 0)
    r = d / 2
    c = hexrgb(color); ct = hexrgb(top)
    f = []
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        p0, p1 = (X + r * math.cos(a0), Y + r * math.sin(a0)), (X + r * math.cos(a1), Y + r * math.sin(a1))
        f.append(([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], (math.cos(am), math.sin(am), 0), c))
    f.append(([(X + r * math.cos(2 * math.pi * i / n), Y + r * math.sin(2 * math.pi * i / n), z1) for i in range(n)], (0, 0, 1), ct))
    prims.append({'faces': f, 'c': (X, Y, (z0 + z1) / 2)})

# ---------------------------------------------------------------- scena (PCB v1.3)
def build_scene():
    prims.clear()
    zt = ZB
    # SMD
    R = '#2a2a2a'; C = '#b88a4a'
    for (x, y, vert) in ((36.5, 16.0, 1), (36.5, 19.7, 1), (43.5, 28.2, 1), (45.5, 28.2, 1)):
        box(x, y, 1.3, 2.1, zt, zt + 0.5, R)
    for (x, y) in ((44.5, 31.5), (39.5, 41.2), (29.0, 33.5), (29.0, 35.3)):
        box(x, y, 2.1, 1.3, zt, zt + 0.5, R)
    box(39.2, 17.9, 1.3, 2.1, zt, zt + 0.7, C)
    for (x, y) in ((37.0, 27.8), (41.0, 27.8), (27.0, 41.7), (43.0, 41.2)):
        box(x, y, 2.1, 1.3, zt, zt + 0.7, C)
    box(36.0, 43.8, 1.6, 2.9, zt, zt + 1.1, '#111111')                       # Q1 SOT-23
    box(31.0, 44.0, 4.3, 2.6, zt, zt + 2.3, '#262626', band=0.7)             # D1 SS14
    box(41.0, 48.0, 4.3, 2.6, zt, zt + 2.3, '#262626', band=0.7)             # D2 TVS
    box(42.0, 44.2, 4.6, 3.4, zt, zt + 1.6, '#c9b77a')                       # F1 PTC
    # THT a mano
    box(39.0, 24.5, 4.6, 3.8, zt, zt + 4.8, '#161616')                       # U2 MCP1700
    box(44.5, 24.5, 4.6, 3.8, zt, zt + 4.8, '#161616')                       # Q2 BC547
    cyl(38.75, 34.5, 5.4, zt, zt + 12.0, '#1b2f55', top='#b0b0b0')           # C1 100uF
    box(17.75, 45.25, 7.5, 7.5, zt, zt + 8.0, '#2e9e5b')                     # U1 morsetto
    # zoccoli femmina (Digispark, DS3231) e pin maschi (moduli saldati)
    box(9.0, 12.5, 2.54, 15.24, zt, zt + 8.5, '#202020')                     # X1
    box(9.0, 36.5, 2.54, 15.24, zt, zt + 8.5, '#202020')                     # X2
    for (cx, cy, dx) in ((27.5, 6.0, 15.24), (27.5, 13.0, 15.24), (28.21, 20.0, 10.16), (26.45, 28.5, 15.24), (26.45, 39.3, 15.24)):
        box(cx, cy, dx, 2.54, zt, zt + 2.5, '#1a1a1a')
    zm = zt + 2.5                                                            # moduli saldati: plastica 2,5 mm
    box(27.5, 6.0, 25.0, 1.6, zm, zm + 22.0, '#1b5ba8')                      # INA219 0x41 (in piedi)
    box(27.5, 13.0, 25.0, 1.6, zm, zm + 22.0, '#1b5ba8')                     # INA219 0x40
    box(28.21, 20.0, 13.0, 1.6, zm, zm + 11.0, '#5a2d8c')                    # BME280
    box(26.3, 33.9, 16.0, 14.0, zm, zm + 1.6, '#1f3f86')                     # BSS138 (piatto)
    zs = zt + 8.5                                                            # moduli su zoccolo
    box(9.0, 12.5, 1.6, 20.0, zs, zs + 18.0, '#175a2a')                      # Digispark
    box(9.0, 36.5, 1.6, 22.0, zs, zs + 38.0, '#1d4f9a')                      # DS3231 ZS-042
    box(5.6, 36.5, 5.0, 20.0, zs + 16.0, zs + 36.0, '#9a9a9a')               # portabatteria CR2032
    # CN3722 sollevato sui 4 fili
    for (x, y) in ((77.5, 21.2), (77.5, 26.3), (55.5, 42.8), (60.6, 42.8)):
        box(x, y, 1.0, 1.0, zt, zt + 8.5, '#c9c9c9')
    zc = zt + 8.5
    box(64.5, 25.0, 31.0, 45.0, zc, zc + 1.6, '#2b66b3')                     # circuito
    box(62.0, 20.0, 14.0, 14.0, zc + 1.6, zc + 11.0, '#222222')              # induttanza
    cyl(73.0, 10.0, 9.0, zc + 1.6, zc + 13.0, '#222233')
    cyl(73.0, 40.0, 9.0, zc + 1.6, zc + 13.0, '#222233')
    box(56.0, 36.0, 12.0, 8.0, zc + 1.6, zc + 6.0, '#b5b5b5')                # dissipatore
    return prims

# ---------------------------------------------------------------- proiezione
def render(az, el, name, S=22, labels=None):
    ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
    ce, se = math.cos(math.radians(el)), math.sin(math.radians(el))
    Wd, Hd = 2600, 1700
    cx, cy = Wd / 2, Hd / 2 + 230
    SS = 2                                                                    # supersampling
    S_ = S * SS
    def rot(X, Y): return X * ca - Y * sa, X * sa + Y * ca
    def proj(p):
        x1, y1 = rot(p[0], p[1])
        return (cx * SS + x1 * S_, cy * SS - (p[2] * ce + y1 * se) * S_), y1 * ce - p[2] * se
    img = Image.new('RGB', (Wd * SS, Hd * SS), (246, 246, 244))
    d = ImageDraw.Draw(img)
    light = np.array([-0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    cam = np.array([0, -ce, se])
    def face(pts, n, rgb):
        nx, ny = rot(n[0], n[1])
        n1 = np.array([nx, ny, n[2]])
        if n1 @ cam <= 1e-6: return
        sh = 0.50 + 0.50 * max(0.0, float(n1 @ light))
        col = tuple(int(min(255, c * sh)) for c in rgb)
        d.polygon([proj(p)[0] for p in pts], fill=col)
    # ombra morbida sotto la scheda
    for k in range(6):
        sh = [proj(W(x, y, 0))[0] for (x, y) in ((-2 - k, -2 - k), (82 + k, -2 - k), (82 + k, 52 + k), (-2 - k, 52 + k))]
        d.polygon(sh, fill=(236 - k * 2, 236 - k * 2, 234 - k * 2))
    # pcb: lati
    box(40, 25, 80, 50, 0, ZB, '#175a2a')
    for f in prims[-1]['faces'][1:]: face(*f)
    prims.pop()
    # texture (faccia superiore) per mappatura inversa
    out = np.asarray(img).copy()
    uu, vv = np.meshgrid(np.arange(Wd * SS), np.arange(Hd * SS))
    sx = (uu - cx * SS) / S_; sy = (cy * SS - vv) / S_
    y1 = (sy - ZB * ce) / se; x1 = sx
    X = x1 * ca + y1 * sa; Y = -x1 * sa + y1 * ca
    bx = X + 40.0; by = 25.0 - Y
    m = (bx >= 0) & (bx < 80) & (by >= 0) & (by < 50)
    tx = np.clip((bx * TW / 80).astype(int), 0, TW - 1); ty = np.clip((by * TH / 50).astype(int), 0, TH - 1)
    out[m] = TEX[ty[m], tx[m]]
    img = Image.fromarray(out); d = ImageDraw.Draw(img)
    # componenti: dal piu lontano al piu vicino
    P = sorted(prims, key=lambda p: -(rot(p['c'][0], p['c'][1])[1] * ce - p['c'][2] * se))
    for p in P:
        for (pts, n, rgb) in p['faces']: face(pts, n, rgb)
    img = img.resize((Wd, Hd), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    # etichette: colonne a sinistra / destra con linee guida
    if labels:
        pts = []
        for (txt, (x, y, z)) in labels:
            (u, v), _ = proj(W(x, y, z))
            pts.append((txt, u / SS, v / SS))
        left = sorted([p for p in pts if p[1] < Wd / 2], key=lambda p: p[2])
        right = sorted([p for p in pts if p[1] >= Wd / 2], key=lambda p: p[2])
        for col, xs, anc in ((left, 40, 'l'), (right, Wd - 40, 'r')):
            n = len(col); y0 = 230; dy = (Hd - 330) / max(n, 1)
            for i, (txt, u, v) in enumerate(col):
                ly = y0 + i * dy
                tw = d.textlength(txt, font=FONT)
                bx0 = xs if anc == 'l' else xs - tw - 16
                d.line([(bx0 + (tw + 16 if anc == 'l' else tw + 16), ly + 20), (u, v)], fill=(60, 60, 60), width=2)
                d.rounded_rectangle([bx0, ly, bx0 + tw + 16, ly + 42], radius=8, fill=(255, 255, 255), outline=(90, 90, 90), width=2)
                d.text((bx0 + 8, ly + 3), txt, fill=(20, 20, 20), font=FONT)
                d.ellipse([u - 6, v - 6, u + 6, v + 6], fill=(220, 40, 40))
    d.text((40, 30), 'PCB MCucco OGN Solar %s (80 x 50 mm): vista 3D con i componenti montati' % VER, fill=(20, 20, 20), font=FONTB)
    d.text((40, 80), 'Quote dei moduli indicative; cavi (pacco, pannello, Mini560, Pi) non disegnati.', fill=(90, 90, 90), font=FONT)
    img.save(name)

import os
VER = 'v1.6' if os.environ.get('BSS') == 'v16' else ('v1.5' if os.environ.get('PACCO') == 'v15' else 'v1.3')
PACCO_LAB = ('PACCO+ (pad in alto)', (44.35, 3.95, 1.6)) if os.environ.get('PACCO') == 'v15' else ('PACCO+ (v1.3, sotto il CN3722)', (77.5, 32.0, 1.6))
LAB = [
    ('INA219 0x41 CARICA (saldato)', (27.5, 6.0, 20)), ('INA219 0x40 BATT (saldato)', (27.5, 13.0, 20)),
    ('BME280 (saldato)', (28.2, 20.0, 12)), ('BSS138 (saldato)', (26.3, 33.9, 5)),
    ('Digispark (zoccolo)', (9.0, 12.5, 24)), ('DS3231 (zoccolo)', (9.0, 36.5, 40)),
    ('CN3722 (sollevato)', (64.5, 25.0, 20)), ('C1 100uF (a mano)', (38.75, 34.5, 14)),
    ('U2 MCP1700', (39.0, 24.5, 6.5)), ('Q2 BC547', (44.5, 24.5, 6.5)),
    ('Q1 AO3401A', (36.0, 43.8, 3)), ('D1 SS14', (31.0, 44.0, 4)), ('D2 SMAJ5.0A', (41.0, 48.0, 4)),
    ('F1 PTC 2A', (42.0, 44.2, 3.5)), ('U1 morsetto 5V (Mini560)', (17.75, 45.25, 10)),
    PACCO_LAB,
]
if __name__ == '__main__':
    build_scene()
    render(28, 52, 'pcb3d-vista1.png', S=18, labels=LAB)
    render(-38, 46, 'pcb3d-vista2.png', S=18, labels=LAB)
    print('ok')
