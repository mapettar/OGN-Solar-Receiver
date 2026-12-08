# BOM per JLCPCB (bozza, v0.1)

- Solo componenti SMD del PCB; moduli, strip femmina, morsetto U1, pad e pin si montano a mano.
- Codici LCSC compilati solo dove verificati sul sito JLCPCB/LCSC; per i passivi 0805 lasciare vuoto: il BOM Tool propone la parte Basic equivalente.
- Da verificare nel BOM Tool: disponibilità/classificazione (Basic o Extended) di C39051, C113952, C207074, C2919762 e del condensatore 100 µF.
- Manca il file CPL (posizioni): si genera dal layout KiCad quando il PCB è disegnato.
- F1 passa da 1808 (vecchio schema) a 1812: i PTC da 2 A a catalogo JLCPCB sono 1812.

## U2 (MCP1700-3302E) – saldato a mano
Mario ha il chip singolo: U2 esce dalla BOM JLCPCB (risparmio di un Extended, ~3 $).
Pinout (datasheet Microchip DS20001826):
- TO-92 (vista da davanti, lato piatto con la scritta, piedini in basso): 1 GND, 2 VIN, 3 VOUT
- SOT-23:  1 GND, 2 VOUT, 3 VIN   (ATTENZIONE: VIN/VOUT invertiti rispetto al TO-92)
Footprint nel PCB: se TO-92 -> 3 pad THT passo 2,54 mm; se SOT-23 -> SOT-23 normale.
C4, C5 (1 uF ceramici 0805) restano in BOM: sono obbligatori vicino a VIN e VOUT.

## C1 (100 uF) – saldato a mano
Elettrolitico radiale THT a mano, fuori dalla BOM JLCPCB. Footprint: radiale passo 2,5 mm, corpo 5 mm (Mario: poco più di 5 mm, 12 mm alto), fori 0,9 mm, pad 1,7 mm.
Tensione >= 10 V (rail a 5 V). Il polo + va sul lato VCC85 (dopo D1), il - su GND (striscia chiara sul corpo = -).
Altezza: se sta sotto un modulo deve stare sotto ~8 mm (modulo su strip da 8,5 mm); un 6,3x11 NON ci sta.
U2 TO-92: foto verificata MCP1700-3302E/TO. Pinout (lato piatto verso di te, piedini in basso): 1 GND, 2 VIN, 3 VOUT.

## Q2 – BC547 (TO-92) saldato a mano
Mario ha già il BC547: Q2 esce dalla BOM JLCPCB (restano Extended solo D2 e F1).
Pinout BC547 TO-92 (lato piatto verso di te, piedini in basso): 1 = C (collettore), 2 = B (base), 3 = E (emettitore).
NB: diverso dal BC847 SOT-23. Nets: B = R4/R3, C = R5 -> GATE, E = GND.
