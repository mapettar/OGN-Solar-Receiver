#!/usr/bin/env python3
"""Genera lo schema di collegamento del nuovo PCB (SVG). Uso: python3 genera_schema.py out.svg"""
import sys

W, H = 2650, 2000
C = dict(pwr="#8b1a1a", v5="#e07020", v33="#e02020", sda="#1f5fd0", scl="#2a9a3a",
         p1="#7a2fb0", bat="#8b1a1a", gnd="#222222", txt="#222222")
o = []


def add(s):
    o.append(s)


def text(x, y, t, size=20, color=None, anchor="start", weight="normal", style="normal"):
    add(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" '
        f'fill="{color or C["txt"]}" text-anchor="{anchor}" font-weight="{weight}" font-style="{style}">{t}</text>')


def box(x, y, w, h, title, sub=None, fill="#eef3fb", stroke="#444", tsize=24, ty=30, subtop=False):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
    text(x + w / 2, y + ty, title, tsize, anchor="middle", weight="bold")
    if sub:
        sub = sub if isinstance(sub, list) else [sub]
        for i, s in enumerate(sub):
            yy = (y + 56 + 20 * i) if subtop else (y + h - 14 - 20 * (len(sub) - 1 - i))
            text(x + w / 2, yy, s, 16, anchor="middle", color="#555")


def wire(pts, color, width=4, dots=(), hops=()):
    d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>')
    for (x, y) in dots:
        add(f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/>')


def hop(x, y, color):
    """piccolo ponte per un incrocio senza collegamento (linea orizzontale che scavalca)"""
    add(f'<rect x="{x-9}" y="{y-5}" width="18" height="10" fill="white"/>')
    add(f'<path d="M {x-9},{y} Q {x},{y-16} {x+9},{y}" fill="none" stroke="{color}" stroke-width="4"/>')


def gnd(x, y):
    add(f'<path d="M {x},{y} L {x},{y+10} M {x-14},{y+10} L {x+14},{y+10} M {x-9},{y+18} L {x+9},{y+18} M {x-4},{y+26} L {x+4},{y+26}" '
        f'stroke="{C["gnd"]}" stroke-width="3" fill="none"/>')


def res(x, y, label, horiz=True, color="#333", n=70, left=False):
    if horiz:
        add(f'<rect x="{x}" y="{y-12}" width="{n}" height="24" fill="white" stroke="{color}" stroke-width="3"/>')
        text(x + n / 2, y - 18, label, 17, anchor="middle")
    else:
        add(f'<rect x="{x-12}" y="{y}" width="24" height="{n}" fill="white" stroke="{color}" stroke-width="3"/>')
        if left:
            text(x - 20, y + n / 2 + 6, label, 17, anchor="end")
        else:
            text(x + 22, y + n / 2 + 6, label, 17)


def cap(x, y, label, horiz=False, left=False, below=None):
    add(f'<path d="M {x-18},{y} L {x+18},{y} M {x-18},{y+10} L {x+18},{y+10}" stroke="#333" stroke-width="4"/>')
    if below is not None:
        text(x, below, label, 17, anchor="middle")
    elif left:
        text(x - 26, y + 10, label, 17, anchor="end")
    else:
        text(x + 26, y + 10, label, 17)


def diode(x, y, label):  # verticale, anodo in alto
    add(f'<path d="M {x-16},{y} L {x+16},{y} L {x},{y+28} Z M {x-16},{y+28} L {x+16},{y+28}" stroke="#333" stroke-width="3" fill="white"/>')
    text(x + 24, y + 22, label, 17)


def diode_h(x, y, label):  # orizzontale, anodo a sinistra, 40 px
    add(f'<path d="M {x},{y-16} L {x},{y+16} L {x+28},{y} Z M {x+28},{y-16} L {x+28},{y+16}" stroke="#333" stroke-width="3" fill="white"/>')
    text(x + 14, y - 24, label, 17, anchor="middle")


def tag(x, y, name, color, anchor="start"):
    """etichetta di rete (stessa etichetta = stessa rete)"""
    add(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}"/>')
    dx = 12 if anchor == "start" else -12
    text(x + dx, y + 6, name, 18, color=color, anchor=anchor, weight="bold")


def pin(x, y, name, side, color="#333"):
    if side == "l":
        text(x + 8, y + 6, name, 17)
    elif side == "r":
        text(x - 8, y + 6, name, 17, anchor="end")
    elif side == "t":
        text(x, y + 24, name, 17, anchor="middle")
    else:
        text(x, y - 10, name, 17, anchor="middle")
    add(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')


# ------------------------------------------------------------------ sfondo
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="white"/>')
text(40, 38, "Schema di collegamento stazione OGN MCucco — nuovo PCB 80×50 mm (v1.3)", 30, weight="bold")
text(40, 66, "Tutti i simboli di massa (GND) sono collegati tra loro. Stessa etichetta colorata = stessa rete. Linee che si scavalcano con un ponte NON sono collegate.", 18, color="#555", style="italic")

# cornice PCB
add('<rect x="400" y="90" width="1800" height="1850" rx="18" fill="#f7fbf5" stroke="#2d7a2d" stroke-width="4" stroke-dasharray="14 8"/>')
text(420, 120, "NUOVO PCB 80 × 50 mm (4 fori M3 agli angoli)", 22, color="#2d7a2d", weight="bold")

# ------------------------------------------------------------------ esterni sinistra
box(40, 130, 260, 90, "Pannello 20 W", "18 V - attenzione polarità", fill="#fff8dd")
box(40, 320, 260, 130, "Pacco 3S2P 18650", ["6,4 Ah, 12,6 V max", "BMS 3S a bordo"], fill="#fdf0e0")
box(40, 560, 260, 250, "Mini560 / TPS54560", ["buck 5 A, uscita 5,1 V", "fuori scheda, vicino al pacco"], fill="#ece8f5")
pin(300, 180, "+", "r"); pin(300, 205, "−", "r")
pin(300, 370, "P+", "r"); pin(300, 420, "P−", "r")
pin(300, 600, "IN+", "r"); pin(300, 660, "IN−", "r"); pin(300, 705, "OUT+ 5,1V", "r"); pin(300, 745, "OUT−", "r")
gnd(300, 666); gnd(300, 751); gnd(300, 426)

# ------------------------------------------------------------------ pannello -> CN3722 ; BAT+ -> INA 0x41 -> pacco
box(520, 205, 260, 115, "INA219  0x41", ["CARICA (A0 chiuso)", "strip 1×6, 25×22 mm"], fill="#e3f0fb")
pin(520, 262, "Vin−", "l"); pin(780, 262, "Vin+", "r")
add('<rect x="430" y="178" width="26" height="26" fill="#ffe9a8" stroke="#a06000" stroke-width="3"/>')
text(443, 225, "PAN+", 16, anchor="middle"); text(443, 244, "pad", 14, anchor="middle")
wire([(300, 180), (430, 191)], C["pwr"]); wire([(456, 191), (1000, 190)], C["pwr"])
box(1000, 130, 380, 250, "CN3722 HW-854", ["MPPT 3S, 45×31 mm", "4 spezzoni di filo + vite"], fill="#fde5e5", subtop=True)
pin(1000, 190, "IN+", "l"); pin(1000, 330, "IN−", "l"); pin(1120, 380, "BAT+", "b"); pin(1300, 380, "BAT−", "b")
wire([(300, 205), (360, 205), (360, 330), (1000, 330)], C["pwr"])
text(560, 352, "− pannello: cavo saldato sul foro IN−", 16, color=C["pwr"])
gnd(1300, 386)
# uscita CN3722 (BAT+) -> INA 0x41 Vin+
wire([(1120, 380), (1120, 395), (900, 395), (900, 262), (780, 262)], C["pwr"])
text(910, 389, "BAT+ → INA 0x41 (carica)", 14, color=C["pwr"])
hop(900, 330, C["pwr"])

# ------------------------------------------------------------------ batteria / VBATT (pacco su pad PACCO+)
wire([(300, 370), (417, 370)], C["bat"])
add('<rect x="417" y="357" width="26" height="26" fill="#ffe9a8" stroke="#a06000" stroke-width="3"/>')
text(442, 404, "PACCO+", 14)
wire([(430, 383), (430, 425), (1220, 425)], C["bat"], dots=[(430, 425), (1030, 425)])
wire([(430, 357), (430, 262), (520, 262)], C["bat"])
hop(430, 330, C["bat"])
text(560, 418, "VBATT = P+ del pacco (cavo saldato sul pad PACCO+)", 18, color=C["bat"], weight="bold")
wire([(1220, 425), (1220, 440)], C["bat"])
res(1220, 440, "R1 56k", horiz=False)
wire([(1220, 510), (1220, 540)], C["bat"], dots=[(1220, 540)])
res(1220, 548, "R2 10k", horiz=False)
wire([(1220, 618), (1220, 640)], C["bat"]); gnd(1220, 640)
wire([(1220, 540), (1340, 540), (1340, 560)], C["bat"])
cap(1340, 560, "C2 100n"); wire([(1340, 570), (1340, 590)], C["bat"]); gnd(1340, 590)
wire([(1340, 540), (1420, 540)], "#a0522d")
tag(1420, 540, "NODO_BATT  (→ P4 Digispark)", "#a0522d")

# INA 0x40
box(640, 450, 260, 190, "INA219  0x40", ["BATTERIA → carico", "A0/A1 aperti"], fill="#e3f0fb")
pin(900, 510, "Vin+", "r"); pin(640, 510, "Vin−", "l")
wire([(1030, 425), (1030, 510), (900, 510)], C["bat"])
wire([(640, 510), (610, 510)], C["pwr"])
add('<rect x="540" y="488" width="70" height="44" rx="6" fill="#fff" stroke="#555" stroke-width="3"/>')
text(575, 516, "JS", 20, anchor="middle", weight="bold")
text(575, 552, "2 pin + ponticello", 14, anchor="middle")
text(575, 568, "interruttore", 14, anchor="middle")
add('<rect x="430" y="498" width="26" height="26" fill="#ffe9a8" stroke="#a06000" stroke-width="3"/>')
text(443, 548, "MINI560", 14, anchor="middle"); text(443, 564, "_IN+", 14, anchor="middle")
wire([(540, 510), (456, 511)], C["pwr"]); wire([(430, 511), (390, 511), (390, 600), (300, 600)], C["pwr"])
text(660, 665, "Vin+ / Vin− = capi dello shunt (R100), NON alimentazione", 15, color="#555", style="italic")

# ------------------------------------------------------------------ U1 +5V
box(440, 790, 150, 150, "U1", ["morsetto 2 poli"], fill="#fdebd8", tsize=20)
pin(440, 850, "+5V", "l"); pin(440, 890, "GND", "l")
wire([(300, 705), (360, 705), (360, 850), (440, 850)], C["v5"])
wire([(300, 745), (330, 745), (330, 890), (440, 890)], C["gnd"]); gnd(330, 896)
wire([(590, 850), (610, 850), (610, 1620)], C["v5"], width=5, dots=[(610, 960), (610, 1380)])
text(625, 835, "+5V (sempre attivo)", 18, color=C["v5"], weight="bold")

# ------------------------------------------------------------------ D1 + Digispark
wire([(610, 960), (660, 960)], C["v5"]); diode_h(660, 960, "D1 1N5817"); wire([(688, 960), (790, 960)], C["v5"], dots=[(790, 960)])
wire([(790, 960), (960, 960)], C["v5"])
text(815, 945, "VCC85", 16, color=C["v5"], weight="bold")
wire([(730, 960), (730, 990)], C["v5"], dots=[(730, 960)]); wire([(800, 960), (800, 990)], C["v5"], dots=[(800, 960)])
cap(730, 990, "C1 100µF", below=1078); cap(800, 990, "C1b 100n", below=1098)
wire([(730, 1000), (730, 1030)], C["v5"]); wire([(800, 1000), (800, 1030)], C["v5"])
gnd(730, 1030); gnd(800, 1030)
text(440, 1135, "VCC85 e GND: due fili corti ai pad del Digispark", 15, color="#555", style="italic")

box(960, 900, 300, 340, "ATtiny85 Digispark", ["Micronucleus v1.6", "P5 e P2: non collegati"], fill="#e8e8f8")
pin(960, 960, "5V", "l"); pin(960, 1020, "P4 (A2)", "l"); pin(960, 1080, "P1 (MOSFET)", "l"); pin(960, 1140, "GND", "l")
pin(1260, 960, "P3 (SCL)", "r"); pin(1260, 1020, "P0 (SDA)", "r")
gnd(930, 1140); wire([(930, 1140), (960, 1140)], C["gnd"])
wire([(940, 1020), (960, 1020)], "#a0522d"); tag(940, 1020, "NODO_BATT", "#a0522d", anchor="end")
wire([(940, 1080), (960, 1080)], C["p1"]); tag(940, 1080, "P1", C["p1"], anchor="end")

# ------------------------------------------------------------------ DS3231
box(960, 1320, 300, 190, "DS3231", ["modulo ZS-042, 1×6", "portabatteria lato esterno"], fill="#e0f4f4")
pin(960, 1380, "VCC", "l"); pin(960, 1450, "GND", "l"); pin(1260, 1380, "SCL", "r"); pin(1260, 1430, "SDA", "r")
wire([(610, 1380), (960, 1380)], C["v5"])
gnd(930, 1450); wire([(930, 1450), (960, 1450)], C["gnd"])
text(970, 1535, "32K e SQW non collegati", 15, color="#555", style="italic")

# ------------------------------------------------------------------ bus 5 V I2C
wire([(1260, 960), (1360, 960), (1360, 1380), (1260, 1380)], C["scl"], dots=[(1360, 1130)])
wire([(1260, 1020), (1320, 1020), (1320, 1430), (1260, 1430)], C["sda"], dots=[(1320, 1190)])
wire([(1360, 1130), (1470, 1130)], C["scl"])
wire([(1320, 1190), (1470, 1190)], C["sda"])
hop(1360, 1190, C["sda"])
text(1275, 945, "SCL 5V", 17, color=C["scl"], weight="bold"); text(1272, 1008, "SDA 5V", 17, color=C["sda"], weight="bold")

# ------------------------------------------------------------------ BSS138
box(1470, 1060, 280, 340, "BSS138", ["level shifter I2C", "2 strip femmina 1×6 (righe a 10,8 mm)"], fill="#fbf6d8")
pin(1470, 1130, "HV2", "l"); pin(1470, 1190, "HV1", "l"); pin(1470, 1260, "HV", "l")
pin(1750, 1130, "LV2", "r"); pin(1750, 1190, "LV1", "r"); pin(1750, 1260, "LV", "r")
wire([(1440, 1260), (1470, 1260)], C["v5"]); tag(1440, 1260, "+5V", C["v5"], anchor="end")
gnd(1610, 1400)

# ------------------------------------------------------------------ lato 3,3 V verso la Pi
wire([(1750, 1130), (1830, 1130)], C["scl"]); res(1830, 1130, "R8 100Ω"); wire([(1900, 1130), (2090, 1130)], C["scl"])
wire([(1750, 1190), (1830, 1190)], C["sda"]); res(1830, 1190, "R7 100Ω"); wire([(1900, 1190), (2090, 1190)], C["sda"])
wire([(1780, 1260), (1750, 1260)], C["v33"]); tag(1780, 1260, "+3V3 (da U2)", C["v33"])
text(1960, 1122, "SCL3V", 17, color=C["scl"], weight="bold"); text(1960, 1182, "SDA3V", 17, color=C["sda"], weight="bold")
add('<rect x="2090" y="1090" width="110" height="260" rx="8" fill="#fff" stroke="#444" stroke-width="3"/>')
text(2145, 1112, "J3", 18, anchor="middle", weight="bold")
for y, n in ((1130, "SCL"), (1190, "SDA"), (1260, "GND"), (1310, "+PI")):
    add(f'<circle cx="2110" cy="{y}" r="9" fill="#ffe9a8" stroke="#a06000" stroke-width="3"/>')
    text(2128, y + 6, n, 16)
text(2020, 1372, "un solo pad da 4 pin 2,54 mm", 15, color="#555", style="italic")

# Raspberry Pi
box(2290, 1080, 340, 300, "Raspberry Pi 3A+", ["bus I2C a 3,3 V (pull-up propri)", "5 V dal MOSFET"], fill="#fbe8ef")
pin(2290, 1130, "pin 5  GPIO3 SCL", "l"); pin(2290, 1190, "pin 3  GPIO2 SDA", "l"); pin(2290, 1260, "pin 6  GND", "l"); pin(2290, 1310, "pin 2/4  5 V", "l")
wire([(2200, 1130), (2290, 1130)], C["scl"]); wire([(2200, 1190), (2290, 1190)], C["sda"])
wire([(2200, 1260), (2290, 1260)], C["gnd"]); wire([(2200, 1310), (2290, 1310)], C["pwr"])
text(2110, 1405, "il pin 1 (3,3 V) della Pi non è collegato", 15, color="#555", style="italic")

# ------------------------------------------------------------------ stadio MOSFET
text(430, 1585, "STADIO MOSFET: accende e spegne la Pi", 22, weight="bold")
wire([(610, 1620), (1090, 1620)], C["v5"], width=5, dots=[(840, 1620), (900, 1620)])
box(1000, 1650, 180, 110, "Q1 AO3401", None, fill="#f2f2f2", tsize=18, ty=62)
pin(1090, 1650, "S", "t"); pin(1000, 1710, "G", "l"); pin(1090, 1760, "D", "b")
wire([(1090, 1620), (1090, 1650)], C["v5"])
# R6 e C3 tra +5V e gate
wire([(900, 1620), (900, 1640)], C["v5"]); res(900, 1640, "R6 10k", horiz=False, n=50)
wire([(900, 1690), (900, 1710)], C["p1"]); 
wire([(840, 1620), (840, 1650)], C["v5"]); cap(840, 1650, "C3 10n", left=True); wire([(840, 1660), (840, 1710)], C["p1"])
wire([(785, 1710), (1000, 1710)], C["p1"], dots=[(840, 1710), (900, 1710)])
# R5 e Q2
wire([(785, 1710), (785, 1730)], C["p1"]); res(785, 1730, "R5 220", horiz=False, n=50); wire([(785, 1780), (785, 1800)], C["p1"])
box(735, 1800, 140, 110, "Q2 BC847", None, fill="#f2f2f2", tsize=16, ty=62)
pin(735, 1855, "B", "l"); pin(785, 1800, "C", "t"); pin(785, 1910, "E", "b")
gnd(785, 1912)
tag(520, 1855, "P1", C["p1"], anchor="end"); wire([(520, 1855), (560, 1855)], C["p1"]); res(560, 1855, "R4 4,7k"); wire([(630, 1855), (735, 1855)], C["p1"], dots=[(690, 1855)])
wire([(690, 1855), (690, 1870)], C["p1"]); res(690, 1870, "R3 100k", horiz=False, n=50, left=True); gnd(690, 1920)
# uscita
wire([(1090, 1760), (1090, 1840), (1180, 1840)], C["pwr"])
add('<rect x="1180" y="1822" width="80" height="36" fill="white" stroke="#333" stroke-width="3"/>'); text(1220, 1814, "F1 PTC 2A", 17, anchor="middle")
wire([(1260, 1840), (1560, 1840)], C["pwr"], dots=[(1340, 1840), (1500, 1840)])
diode(1340, 1850, "D2 TVS"); wire([(1340, 1840), (1340, 1850)], C["pwr"]); wire([(1340, 1878), (1340, 1892)], C["pwr"]); gnd(1340, 1892)
text(1280, 1828, "+PI", 18, color=C["pwr"], weight="bold")
box(1560, 1790, 210, 110, "U2 MCP1700", ["LDO 3,3 V da +PI", "1 µF in/out"], fill="#fde0e0", tsize=20)
pin(1560, 1840, "VIN", "l"); pin(1770, 1840, "VOUT", "r"); gnd(1665, 1900)
wire([(1770, 1840), (1800, 1840)], C["v33"]); tag(1800, 1840, "+3V3", C["v33"])

# +PI verso J3
wire([(1500, 1840), (1500, 1700), (2060, 1700), (2060, 1310), (2110, 1310)], C["pwr"])
text(1520, 1690, "+PI → J3 (alimentazione Pi)", 17, color=C["pwr"], weight="bold")

# ------------------------------------------------------------------ INA/BME lato 3,3 V (etichette)
box(1700, 130, 340, 200, "INA219 0x40 e 0x41", ["pin 1×6: VCC, GND, SCL, SDA", "(Vin− / Vin+ già indicati)"], fill="#e3f0fb", tsize=22)
tag(1725, 190, "+3V3  (VCC)", C["v33"]); tag(1725, 218, "SDA3V", C["sda"]); tag(1725, 246, "SCL3V", C["scl"])
text(1890, 224, "GND", 18, weight="bold"); gnd(1950, 212)
box(1700, 370, 340, 190, "BME280", ["modulo 13×11 mm, strip 1×4", "VIN, GND, SCL, SDA - indirizzo 0x76"], fill="#e3f7e6", tsize=22)
tag(1725, 430, "+3V3  (VIN)", C["v33"]); tag(1725, 458, "SDA3V", C["sda"]); tag(1725, 486, "SCL3V", C["scl"])
text(1890, 464, "GND", 18, weight="bold"); gnd(1950, 452)

# legenda
text(1700, 620, "LEGENDA", 20, weight="bold")
for i, (col, name) in enumerate(((C["v5"], "+5V sempre attivo (Mini560)"), (C["pwr"], "batteria / pannello / +PI (5 V commutato)"),
                                  (C["v33"], "+3V3 (LDO su scheda)"), (C["sda"], "SDA"), (C["scl"], "SCL"), (C["p1"], "P1: comando MOSFET"))):
    add(f'<rect x="1700" y="{640 + i*30}" width="40" height="8" fill="{col}"/>'); text(1755, 650 + i * 30, name, 17)
text(1700, 850, "Pad / fori sul PCB (da saldare, non morsettiere):", 17, weight="bold")
for i, t in enumerate(("PAN+ (cavo + pannello)", "PACCO+ (cavo + del pacco)", "MINI560_IN+ (filo verso il Mini560)", "BAT+, BAT−, IN−, IN+ (fori del CN3722)", "J3: un pad da 4 pin (SCL, SDA, GND, +PI)", "Unica morsettiera: U1 (+5V e GND dal Mini560)")):
    text(1700, 878 + i * 24, "• " + t, 16)

add("</svg>")
open(sys.argv[1] if len(sys.argv) > 1 else "schema-collegamento-pcb.svg", "w").write("\n".join(o))
