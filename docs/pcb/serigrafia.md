# Serigrafia PCB – testi da mettere sul layer F.Silkscreen (v0.1)

Regola: ogni componente ha il suo designatore (R1, C2...) accanto e, dove si può sbagliare il verso,
un segno di polarità/orientamento. Testo minimo 1 mm, spessore linea 0,15 mm (leggibile da JLCPCB).
Il layer è quello superiore (lato componenti). Niente serigrafia sopra i pad.

## Moduli (strip femmina): contorno del modulo + nome pin accanto a OGNI pin
| Rif | Scritta | Etichette pin (nell'ordine fisico) | Orientamento |
|---|---|---|---|
| X1 | DIGISPARK | P0/SDA, P1, P2, P3/SCL, P4, P5 | quadrato = P0; scritta USB sul lato del connettore |
| X2 | DS3231 | GND, VCC, SDA, SCL, SQW, 32K | quadrato in basso = 32K; indicare "BATT" sul lato portabatteria |
| X3 | BSS138 | HV1 HV2 HV GND HV3 HV4 (alto) / LV1 LV2 LV GND LV3 LV4 (basso) | scrivere "HV 5V" sulla fila in alto e "LV 3V3" su quella in basso (v1.6; v1.3/v1.5: invertite) |
| X4 | INA 0x40 BATT | Vcc Gnd Scl Sda Vin- Vin+ | scrivere "0x40" |
| X5 | INA 0x41 CARICA | Vcc Gnd Scl Sda Vin- Vin+ | scrivere "0x41" |
| X6 | BME280 | VIN GND SCL SDA | |
| X7 | CN3722 | BAT+  BAT-  IN-  IN+ (sui 4 fori) | contorno 45x31 mm tratteggiato |

## Connettori e pad
| Rif | Scritta |
|---|---|
| U1 | "MINI560 IN+ / GND" sul morsetto, polo + marcato "+" |
| J3 | "PI": SCL(5) SDA(3) GND(6) +PI(2/4) – scrivere anche il numero del pin della Pi |
| JS | "SW" (2 pin + ponticello: chiuso = ON) |
| (v1.5) PAN+ | pad tolto | il cavo + del pannello va sul foro IN+ del CN3722 |
| VCC85 / GND | "VCC85" "GND" pad verso Digispark |
| BATT | "BAT+" sul foro del pacco (P+) |

## Componenti discreti (verso e polarità)
| Rif | Valore | Segno da stampare |
|---|---|---|
| R1 | 56k | solo rif+valore |
| R2, R6 | 10k | |
| R3 | 100k | |
| R4 | 4k7 | |
| R5 | 220 | |
| R7, R8 | 100 | "SDA" "SCL" accanto |
| C1 | 100u 16V | "+" sul pad positivo; contorno cerchio 5,5 mm; pad quadrato = + |
| C1b, C2 | 100n | |
| C3 | 10n | |
| C4 | 1u | "VIN" accanto (lato U2 pin 2) |
| C5 | 1u | "3V3" accanto (lato U2 pin 3) |
| D1 | SS14 | barra del catodo (K) sul lato VCC85 |
| D2 | SMAJ5.0A | barra del catodo sul lato +PI |
| F1 | PTC 2A | solo rif |
| Q1 | AO3401A | "S" "G" "D" accanto ai 3 pin; tacca sul pin 1 |
| Q2 | BC547 | TO-92: sagoma con LATO PIATTO disegnato + lettere C B E sotto i 3 pad |
| U2 | MCP1700 3V3 | TO-92: sagoma con LATO PIATTO + "GND VIN OUT" (1,2,3) sotto i pad |

## Generali
- Titolo scheda: "MCucco OGN Solar v1  IU6SVB  2026-12".
- Sulle strip dei moduli: freccia "▲ pin1" sul primo pin.
- Marcare "TOP" il lato dove si montano i moduli.
- Pad pin 1 sempre quadrato.

# PRIORITÀ (richiesta di Mario): tutto ciò che salda a mano + tutti i pad dei cavi
Questi testi sono OBBLIGATORI, grandi (>= 1,2 mm), vicino al pad e mai coperti dai componenti.

## Componenti saldati a mano
| Rif | Scritta vicino ai pad |
|---|---|
| U2 | "U2 MCP1700 3V3" + sotto i 3 pad: "GND  VIN  OUT" (1-2-3), disegno del lato piatto |
| Q2 | "Q2 BC547" + sotto i 3 pad: "C  B  E", disegno del lato piatto |
| C1 | "C1 100u 16V", "+" sul pad quadrato, "-" sull'altro |
| Strip moduli X1..X7 | nome modulo + etichetta di ogni pin |
| JS | "SW" + "ON = ponticello" |

## Pad per cavi / fili
| Pad | Scritta | Cavo |
|---|---|---|
| U1 morsetto | "MINI560 +" e "MINI560 -" | dal Mini560 (+5V entrata) |
| J3 (4 pad) | "SCL 5", "SDA 3", "GND 6", "+PI 2/4" (numeri = pin GPIO della Pi) | verso la Pi, 24 AWG o più grosso per +PI e GND |
| (v1.5) PAN+ | pad tolto | il cavo + del pannello va sul foro IN+ del CN3722 |
| BAT+ (foro CN3722) | "BAT+" | uscita CN3722 → INA 0x41 Vin+ (NON il pacco) |
| PACCO+ (pad, v1.5 in alto) | "PACCO +" | + pacco batteria |
| BAT- (foro CN3722) | "BAT- pacco" | - pacco batteria |
| IN+ / IN- (fori CN3722) | "IN+ pann" / "IN- GND" | ingresso pannello |
| VCC85 / GND | "5V DIGI" / "GND" | fili al Digispark |
