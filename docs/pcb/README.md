# PCB MCucco (80 × 50 mm, 2 strati, saldatura a mano + SMD JLCPCB)

Scheda per la stazione OGN solare: traslatore BSS138, due INA219, BME280, CN3722 (HW-854, sollevato), DS3231 e Digispark su strip femmina, interruttore a MOSFET (AO3401A + BC547), LDO MCP1700.

## Versioni
| Versione | Stato | Differenza |
|---|---|---|
| v1.2 | ordine annullato | INA 0x41 sul pannello (sbagliato) |
| **v1.3** | **ordinata (8 dic 2026)** | INA 0x41 sulla carica: BAT+ del CN3722 → INA 0x41 Vin+; Vin− → pacco (pad PACCO+). Pannello diretto su IN+ |
| **v1.5** | solo file, non ordinata | pad PAN+ tolto (cavo + pannello direttamente sul foro IN+) e pad PACCO+ in alto, fuori dal CN3722 (v1.3: pad sotto il modulo, saldare il cavo prima di montarlo) |

## Collegamenti di potenza (v1.3; schema e disposizione nel repo mostrano la v1.5, che differisce solo per il pad PAN+ tolto e la posizione di PACCO+)
- Pannello + → IN+ del CN3722 (v1.3: passa dal pad PAN+); pannello − → foro IN−.
- CN3722 BAT+ → INA 0x41 (Vin+) → Vin− → nodo VBATT (pad PACCO+, cavo + del pacco).
- Nodo VBATT → INA 0x40 (Vin+) → Vin− → interruttore JS → Mini560 (fuori scheda).
- Il nodo VBATT alimenta anche il partitore R1/R2 (P4 del Digispark). Pacco − sul foro BAT−.
- L'INA 0x41 legge la corrente totale in uscita dal CN3722 (carica + consumo); carica netta = 0x41 − 0x40.

## File
- `schema-collegamento-pcb.png/.svg`, `lista-net.md/.csv`, `netlist-bozza.md`, `serigrafia.md`
- `mcucco-ogn-easyeda-v1.3.zip` (importabile in EasyEDA Pro), `mcucco-ogn.kicad_pcb`, `v1.5/`
- `bom-jlcpcb.csv`, `bom-jlcpcb-LEGGIMI.md` (13 voci SMD con codici LCSC; i moduli e i THT si saldano a mano)
- `layout/` generatore Python (`build.py`, `export.py`, `recheck.py`...); `PACCO=v15 python3 build.py && PACCO=v15 python3 export.py` genera la v1.5
- Rotazioni da correggere nel PickAndPlace per JLCPCB: Q1 180°, R1, R2, R3, R4, C2 90° (EasyEDA riporta 0° per tutti)

## Vista 3D (promemoria per il montaggio v1.3)
`3d/pcb3d-v1.3-vista1.png` e `vista2.png`: scheda con i componenti montati (moduli INA219 e BME280 saldati, BSS138 piatto, Digispark e DS3231 su zoccolo, CN3722 sollevato). Quote dei moduli indicative, cavi non disegnati. Generate da `layout/texture3d.py` + `layout/render3d.py`.
