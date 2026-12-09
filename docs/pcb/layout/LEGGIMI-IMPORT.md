# Layout PCB MCucco – come importarlo in EasyEDA Pro

File: `mcucco-ogn-easyeda.zip` (contiene `mcucco-ogn.kicad_pcb`, formato KiCad 5.1, 80×50 mm, 2 strati).
Import: EasyEDA Pro -> File -> Apri/Import -> KiCad -> scegli lo zip.

## Dopo l'import controllare
1. Piano di massa GND sul lato inferiore (B.Cu): se non compare, creare "Copper Area" GND su tutta la scheda lato Bottom (distanza 0,3 mm) e "Ricostruisci". Gli spoke termici attivarli sui pad THT.
2. DRC di EasyEDA (regole: distanza 0,2 mm, pista min 0,3 mm, via 0,8/0,4 mm, bordo 0,5 mm).
3. Componenti saldati a mano (NON nella BOM SMT): X1-X7, J3, U1, JS1-2, W1-4, U2, Q2, C1, fori CN3722: nel flusso ordine SMT segnarli come "non montare".
4. Assegnare i codici LCSC dalla BOM (`../bom-jlcpcb.csv`) ai componenti SMD: R/C 0805, D1 SS14, D2 SMAJ5.0A, F1 PTC 1812, Q1 AO3401A.
5. Orientamento polarizzati: D1/D2 pad 1 = catodo (barra), Q1 SOT-23 pin 1=G, 2=S, 3=D; verificare la rotazione nella CPL di EasyEDA.

## Hand-soldering
- U2 MCP1700 e Q2 BC547 (TO-92): lato piatto rivolto verso il BASSO della scheda (verso il bordo con J3), piedini da sinistra a destra: U2 = GND, VIN(+PI), VOUT(3V3); Q2 = C, B, E.
- C1 100 µF: polo + sul pad quadrato.

## Rigenerare
`python3 build.py && python3 export.py` (richiede shapely, numpy, matplotlib). Piazzamento in `placement.py`, serigrafia in `silk.py`.

## Varianti
`PACCO=v15 BSS=v16 python3 build.py && PACCO=v15 BSS=v16 python3 export.py && PACCO=v15 BSS=v16 python3 recheck.py` genera la v1.6 (pad PAN+ tolto, PACCO+ in alto, righe del BSS138 scambiate: HV sopra, LV sotto). Solo `PACCO=v15` dà la v1.5 (BSS138 come nella v1.3). Senza la variabile si ottiene la v1.3 (ordinata).
