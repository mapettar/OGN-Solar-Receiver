#!/usr/bin/env python3
"""Disposizione per blocchi del PCB 80x50 mm (bozza). Uso: python3 genera_disposizione.py out.svg"""
import sys
S = 20.0          # px per mm
OX, OY = 80, 90   # origine scheda nel disegno
W, H = 80, 50
o = []
def X(x): return OX + x * S
def Y(y): return OY + y * S
def add(s): o.append(s)
def txt(x, y, t, size=14, col="#222", anchor="start", w="normal", it="normal"):
    add(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{w}" font-style="{it}">{t}</text>')
def rect(x, y, w, h, fill="none", stroke="#444", sw=2, dash=None, rx=0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
def circ(x, y, d, fill="#fff", stroke="#a06000", sw=2):
    add(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="{d*S/2:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def slot(x, y, w, l, vertical=True):
    if vertical: add(f'<rect x="{X(x-w/2):.1f}" y="{Y(y-l/2):.1f}" width="{w*S:.1f}" height="{l*S:.1f}" rx="{w*S/2:.1f}" fill="#fff" stroke="#a06000" stroke-width="2"/>')
    else: add(f'<rect x="{X(x-l/2):.1f}" y="{Y(y-w/2):.1f}" width="{l*S:.1f}" height="{w*S:.1f}" rx="{w*S/2:.1f}" fill="#fff" stroke="#a06000" stroke-width="2"/>')
def pads(x, y, n, names, horiz=True, sq=True, size=1.7):
    for i in range(n):
        px, py = (x + i*2.54, y) if horiz else (x, y + i*2.54)
        d = size
        if i == 0 and sq: add(f'<rect x="{X(px-d/2):.1f}" y="{Y(py-d/2):.1f}" width="{d*S:.1f}" height="{d*S:.1f}" fill="#ffe9a8" stroke="#a06000" stroke-width="2"/>')
        else: circ(px, py, d, fill="#ffe9a8")
        circ(px, py, 0.9, fill="#fff", stroke="#a06000", sw=1.5)
        if names:
            if horiz: txt(px, py + (2.0 if True else 0), names[i], 11, anchor="middle")
            else: txt(px + 1.3, py + 0.25, names[i], 12)

W_PX, H_PX = int(OX*2 + W*S + 520), int(OY + H*S + 140)
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_PX}" height="{H_PX}" viewBox="0 0 {W_PX} {H_PX}"><rect width="100%" height="100%" fill="white"/>')
txt(0, -3.8, "Disposizione per blocchi - PCB 80 × 50 mm (bozza v0.1, vista dall'alto, scala 1 mm = 20 px)", 24, w="bold")
txt(0, -2.6, "Moduli in piedi su strip femmina: in pianta occupano solo la striscia (linea sottile). Sotto i moduli (sollevati ~8,5 mm) restano libere le aree per i componenti SMD.", 14, col="#555", it="italic")
# scheda
rect(0, 0, W, H, fill="#f2faf0", stroke="#2d7a2d", sw=4, rx=8)
for cx, cy in ((3.5,3.5),(3.5,46.5)):
    circ(cx, cy, 6.0, fill="none", stroke="#bbb", sw=1.5); circ(cx, cy, 3.2, fill="#fff", stroke="#555")
# aree SMD libere
rect(12.5, 3, 35, 44, fill="#fffbe6", stroke="#d8c46a", sw=1.5, dash="8 6")
txt(22.3, 44.6, "zona SMD (R, C, Q, D1, F1, D2, U2), anche sotto i moduli", 11, col="#8a7a2a", it="italic")
# Digispark
rect(7, 2.5, 4, 20, fill="#e8e8f8", stroke="#7777bb", sw=1.5, dash="6 4")
pads(9, 6.15, 6, ["P0 SDA","P1","P2","P3 SCL","P4","P5"], horiz=False)
txt(1.2, 1.9, "Digispark 20 mm", 13, w="bold", col="#3a3a99")
# DS3231
rect(7, 25.5, 4, 22, fill="#e0f4f4", stroke="#559999", sw=1.5, dash="6 4")
rect(2.5, 29, 4.5, 15, fill="#cceeee", stroke="#559999", sw=1, dash="3 3")
pads(9, 30.15, 6, ["GND","VCC","SDA","SCL","SQW","32K"], horiz=False, sq=False)
add(f'<rect x="{X(9-0.85):.1f}" y="{Y(42.85-0.85):.1f}" width="{1.7*S:.1f}" height="{1.7*S:.1f}" fill="#ffe9a8" stroke="#a06000" stroke-width="2"/>'); circ(9,42.85,0.9,fill="#fff")
txt(1.2, 25.1, "DS3231 22 mm", 13, w="bold", col="#1f6b6b"); txt(2.6, 28.6, "portabatteria (sporge)", 10, col="#1f6b6b")
txt(12.4, 21.5, "gap 3 mm", 11, col="#555"); 
# via I2C
circ(14.6, 15.6, 1.0, fill="#cde", stroke="#1f5fd0"); txt(15.8, 15.9, "via SDA/SCL (incrocio)", 11, col="#1f5fd0")
# INA 0x41 e 0x40 (strisce orizzontali, moduli in piedi 25 mm)
for yy, nm in ((6, "INA219 0x41 CARICA"), (13, "INA219 0x40 BATTERIA")):
    rect(15, yy-0.9, 25, 1.8, fill="#e3f0fb", stroke="#5588cc", sw=1.5, dash="6 4")
    pads(21.15, yy, 6, ["Vcc","Gnd","Scl","Sda","Vin−","Vin+"], horiz=True)
    txt(15, yy-1.3, nm + " (25 mm in piedi)", 12, w="bold", col="#2a5ea0")
# BME280
rect(21, 19.2, 13, 1.6, fill="#e3f7e6", stroke="#55aa66", sw=1.5, dash="6 4")
pads(24.4, 20, 4, ["VIN","GND","SCL","SDA"], horiz=True); txt(21, 18.8, "BME280 (13×11 mm)", 12, w="bold", col="#2a7a3a")
# BSS138
rect(18.3, 26.9, 16, 14, fill="#fbf6d8", stroke="#bba833", sw=1.5, dash="6 4")
pads(20.1, 28.5, 6, ["LV1","LV2","LV","GND","LV3","LV4"], horiz=True)
pads(20.1, 39.3, 6, ["HV1","HV2","HV","GND","HV3","HV4"], horiz=True, sq=False)
txt(18.3, 26.2, "BSS138 16×14 mm, 2 strip 1×6 a 10,8 mm", 12, w="bold", col="#8a7a10")
# terminali e pad
rect(14, 41.5, 7.5, 7.5, fill="#fdebd8", stroke="#c97a30", sw=2); txt(14.4, 45.5, "U1 morsetto", 11); txt(14.4, 47, "3,5 mm, 2 poli", 10)
pads(26, 47.5, 4, ["SCL","SDA","GND","+PI"], horiz=True, size=1.9); txt(26, 45.7, "J3 → Pi (4 pin 2,54 mm)", 11)
rect(43.4, 3.0, 1.9, 1.9, fill="#ffe9a8", stroke="#a06000"); txt(40.2, 2.4, "PAN+ pad", 11)
rect(76.7, 31.1, 1.9, 1.9, fill="#ffe9a8", stroke="#a06000"); txt(66.5, 31.6, "PACCO+ pad", 11)
circ(15.2, 17.8, 1.7, fill="#ffe9a8"); circ(15.2, 20.3, 1.7, fill="#ffe9a8"); txt(13, 23.2, "JS: 2 pin + ponticello", 10)
rect(17.5, 16.9, 1.7, 1.7, fill="#ffe9a8", stroke="#a06000"); txt(19.6, 18.2, "MINI560_IN+", 10)
txt(12.8, 6.3, "VCC85/GND: fili al Digispark", 9)
pads(13.4, 8.2, 2, ["VCC85","GND"], horiz=False, sq=False, size=1.5)
# CN3722 (fino al bordo destro, sollevato sui suoi 4 fili: i fori M3 restano sotto)
rect(49, 2.5, 31, 45, fill="#fde5e5", stroke="#cc6666", sw=2.5, dash="10 6")
for cx, cy in ((76.5,3.5),(76.5,46.5)):
    circ(cx, cy, 6.0, fill="none", stroke="#cc9999", sw=1.5); circ(cx, cy, 3.2, fill="#fff", stroke="#555")
txt(64.5, 7, "CN3722 HW-854", 18, w="bold", col="#a03030", anchor="middle"); txt(64.5, 9, "45×31 mm, sollevato sui 4 fili; fori M3 sotto il modulo", 12, col="#a03030", anchor="middle")
circ(77.5, 21.2, 2.2, fill="#fff"); txt(72.2, 21.7, "BAT+", 12)
slot(77.5, 26.3, 1.6, 2.2, vertical=True); txt(71.6, 27.0, "BAT− (asola)", 12)
circ(55.5, 42.8, 2.2, fill="#fff"); txt(53.2, 45.4, "IN+", 12)
slot(60.6, 42.8, 1.6, 2.2, vertical=False); txt(58.4, 45.4, "IN− (asola)", 12)
circ(76.4, 42.9, 2.7, fill="#fff"); txt(70.2, 45.3, "foro fissaggio (opz.)", 11)
# quote
add(f'<path d="M {X(0):.1f},{Y(52.3):.1f} L {X(80):.1f},{Y(52.3):.1f}" stroke="#666" stroke-width="1.5"/>'); txt(40, 53.5, "80 mm", 13, anchor="middle")
add(f'<path d="M {X(-2.2):.1f},{Y(0):.1f} L {X(-2.2):.1f},{Y(50):.1f}" stroke="#666" stroke-width="1.5"/>'); txt(-4.2, 25, "50", 13)
# legenda a destra
lx = 83.5
txt(lx, 2.5, "Note", 18, w="bold")
notes = ["Pad quadrato = primo pad della striscia.",
 "Digispark dall'alto: P0 (SDA, quadrato) … P5.",
 "DS3231 dall'alto: GND … 32K (quadrato in basso).",
 "Un solo incrocio SDA/SCL: via sul lato inferiore.",
 "Verso dei pad degli INA/BME: da confermare con la foto",
 "dei moduli (qui disegnato da sinistra: Vcc … Vin+).",
 "Altezza con moduli in piedi ≈ 22 + 8,5 = 30,5 mm (la fissa il DS3231).",
 "PCB fissato a stampa 3D con 4 pioli che fanno da distanziale.",
 "Piste di potenza (VBATT, PAN, Mini560): 1,5–2 mm.",
 "Il DS3231 è alimentato a +5 V; BSS138 HV a +5 V.",
 "Asole BAT−/IN−: 1,6×2,2 mm, centro a 5,1 mm dal foro tondo (copre 4,8–5,4 mm)."]
for i, n in enumerate(notes): txt(lx, 4.3 + i*1.45, "• " + n, 13)
add("</svg>")
open(sys.argv[1] if len(sys.argv) > 1 else "disposizione-pcb.svg", "w").write("\n".join(o))
