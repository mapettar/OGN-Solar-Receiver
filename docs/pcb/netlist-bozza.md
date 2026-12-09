# PCB stazione OGN — netlist bozza v0.1 (da verificare pin per pin)

Scheda max 80×50 mm, 4 fori M3 agli angoli, saldatura a mano.
Reti: +5V (sempre attivo, da Mini560), +PI (commutata dal MOSFET), +3V3 (LDO su scheda, alimentato da +PI), GND.

## Alimentazione e MOSFET
| Rif | Valore | Collegamenti |
|---|---|---|
| U1 | unica morsettiera vera (3,5 o 5,08 mm), 2 poli | 1=+5V, 2=GND (dal Mini560) |
| X7 CN3722 (HW-854, 4 fori) | BAT+ = rete CHG (uscita del caricabatterie → Vin+ dell'INA 0x41), BAT−=GND, IN+ = PAN+ (diretto dal pannello), IN−=GND |
| (pacco) | cavo P+ saldato sul pad PACCO+ (v1.5: x 44,35 / y 3,95 mm, in alto, fuori dal modulo CN3722; la v1.3 ordinata ha il pad a x 77,5 / y 32 mm, sotto il modulo); rete VBATT, = Vin− dell'INA 0x41, Vin+ dell'INA 0x40, partitore R1); cavo P− sul foro BAT− del CN3722; nessuna morsettiera |
| PAN+ (v1.5) | pad tolto: il cavo + del pannello si salda direttamente sul foro IN+ del CN3722 (v1.3: pad PAN+ in alto, pista inferiore fino a IN+) |
| JS | 2 pin 2,54 mm + ponticello (interruttore generale): pin A = Vin− dell'INA 0x40, pin B = pad MINI560_IN+ dove si salda il filo verso l'ingresso del Mini560 (fuori scheda) |
| R1 | 56k | VBATT (P+ del pacco) – NODO_BATT |
| R2 | 10k | NODO_BATT – GND |
| C2 | 100n | NODO_BATT – GND |
| D1 | 1N5817/SS14 | anodo +5V, catodo VCC85 |
| C1 | 100 µF elettrolitico (basso, ≤8 mm, a bordo scheda) | VCC85 – GND |
| C1b | 100n 0805 | VCC85 – GND |
| Q1 | AO3401 (SOT-23, G-S-D) | S=+5V, G=GATE, D=PI_RAW |
| R6 | 10k | GATE – +5V |
| C3 | 10n (opz. 100–470n soft start) | GATE – +5V |
| Q2 | BC547 (TO-92, saldato a mano; in alternativa BC847 SOT-23) | B=BASE, C=COLL, E=GND |
| R4 | 4,7k | P1_85 – BASE |
| R3 | 100k | BASE – GND |
| R5 | 220 | COLL – GATE |
| F1 | PTC 1808 2 A | PI_RAW – +PI |
| D2 | TVS 5 V SMA | +PI – GND |
| (J2 eliminato) | +PI confluisce su J3 | |

## Moduli su strip femmina
| Rif | Collegamenti |
|---|---|
| X1 Digispark (1×6, 20 mm) | ordine fisico dalla foto (lato serigrafia): 1=P5 (NC, è il reset: non collegare), 2=P4=NODO_BATT, 3=P3=SCL5V, 4=P2 (NC), 5=P1=P1_85, 6=P0=SDA5V |
| pad VCC85/GND | fili volanti al Digispark: VCC85 (da D1), GND |
| X2 DS3231 (1×6, 22 mm) | ordine fisico dalla foto: 1=32K (NC), 2=SQW (NC), 3=SCL5V, 4=SDA5V, 5=VCC=+5V, 6=GND; portabatteria sul lato esterno della scheda |
| X3 BSS138 (2×1×6, righe a 10,8 mm) | dal lato componenti con la scritta leggibile: fila HV in ALTO (X3A, v1.6), fila LV in BASSO (X3B), pin 1 a sinistra su entrambe (foto del modulo di Mario, 9 dic 2026). HV=+5V, HV1=SDA5V, HV2=SCL5V, LV=+3V3, LV1=SDA3V, LV2=SCL3V, GND su entrambe. Nella v1.3 ordinata e nella v1.5 le righe sono scambiate (LV sopra): il modulo va montato capovolto sopra la scheda (componenti verso il PCB, pin lunghi dalla faccia componenti) |
| X4 INA219 0x40 (batteria→carico), modulo 25×22 mm, 1×6 passo 2,54 | pin 1=Vcc=+3V3, 2=Gnd, 3=Scl=SCL3V, 4=Sda=SDA3V, 5=Vin−=verso interruttore/Mini560 (JS), 6=Vin+=VBATT; A0/A1 aperti → 0x40; morsetto a vite del modulo (passo ~3,5 mm) NON usato |
| X5 INA219 0x41 (CARICA) | stesso footprint; 5=Vin−=VBATT (pacco), 6=Vin+=CHG (BAT+ del CN3722); corrente positiva = entra nel pacco; ponticello A0 chiuso con goccia di stagno → 0x41 |
| X6 BME280 (modulo 13×11 mm, 1×4 femmina, passo 2,54) | pin 1=VIN=+3V3, 2=GND, 3=SCL=SCL3V, 4=SDA=SDA3V (ordine VIN-GND-SCL-SDA, diverso dagli altri moduli) |

## Colonna sinistra: orientamento delle strisce (dal vecchio PCB, confermato da Mario)
Vista dall'alto, dalla cima al fondo della scheda (pad quadrato = primo elencato):
- Digispark: P0 (SDA, quadrato) – P1 (MOSFET) – P2 (NC) – P3 (SCL) – P4 (partitore) – P5 (NC)
- DS3231: GND – VCC – SDA – SCL – SQW (NC) – 32K (NC, quadrato in basso)
Entrambi i moduli stanno con la stessa faccia rivolta verso l'interno (letti dal basso verso l'alto come nelle foto).
Piste I2C tra le due strisce su 2 strati: SDA va dal pad 1 del Digispark al pad 3 del DS3231, SCL dal pad 4 al pad 4: un solo incrocio, risolto con un via sul lato inferiore. Distanza tra le due strisce: 3 mm in più del passo.

## CN3722 HW-854: posizione dei fori (da foto con calibro 45,00 mm, scala ±0,5 %, incertezza ±0,15 mm)
Modulo 45,0 × 31,0 mm, origine = angolo in alto a sinistra con induttanza a sinistra e riga BAT in alto (come foto 1). Quote in mm (x da sinistra, y dall'alto):
| Foro | x | y |
|---|---|---|
| BAT+ | 18,7 | 2,5 |
| BAT− | 24,0 | 2,5 |
| Foro di fissaggio (≈2,7) | 40,4 | 3,6 |
| IN− | 40,3 | 19,4 |
| IN+ | 40,3 | 24,5 |
Passo (foto con righello, 1 mm = 43,5 px, incertezza ±0,1 mm): BAT+↔BAT− ≈ 5,3 mm, IN−↔IN+ ≈ 5,3 mm; Foro ≈ 2,0–2,2 mm. Mario conferma 4,5 mm centro-centro col calibro; le foto danno 5,3: DISCREPANZA APERTA. Nel PCB il secondo foro di ogni coppia è una asola 1,6 × 2,6 mm (passo coperto 4,4–5,4 mm, centro nominale a 4,9 mm dal foro tondo), valida in entrambi i casi. Dalla foto col calibro di Mario le punte sono ~0,5 mm a destra del centro di BAT+: stima centro-centro ≈ 5,0–5,1 mm. Controllo decisivo: bordo esterno-esterno dei due fori = passo + 2,1 mm (7,4 mm se 5,3; 6,6 mm se 4,5). Montaggio: 4 spezzoni di filo rigido stagnato da 1,0–1,2 mm infilati nei fori del modulo e nei fori da 1,6 mm della scheda (tollerano ±0,3 mm); cavi pacco e pannello saldati sugli stessi fori. Un solo foro di fissaggio sul modulo (vite M2,5/M3 + distanziale).
Verificato da Mario con il tester: IN− e BAT− sono in continuità (GND comune).

## 3,3 V per i sensori
U2 MCP1700-3302 (SOT-23): VIN=+PI, GND, VOUT=+3V3; C 1 µF su ingresso e uscita.
Alimentato da +PI (non da +5V) perché con Pi spenta le linee LV non devono restare a 3,3 V (retro-alimentazione dei GPIO).

## Connettore verso la Pi (J3: un solo pad da 4 pin 2,54 mm: SCL, SDA, GND, +PI)
1=SCL3V via R8 100R → GPIO3 (pin 5), 2=SDA3V via R7 100R → GPIO2 (pin 3), 3=GND → pin 6, 4=+PI (5 V commutato) → pin 2 o 4. Il pin 1 (3,3 V) della Pi non è collegato. Attenzione: +PI e GND portano l'alimentazione della Pi (fino a ~1–2 A di picco con il modem): fili da 24 AWG, non Dupont sottili; valutare un secondo pad GND.
Pull-up SDA3V/SCL3V: quelli del modulo BSS138 lato LV; non aggiungerne altri.

## Punti aperti
- Ordine e verso delle strisce Digispark/DS3231 risolti (vedi sezione Colonna sinistra).
- IN-Batt: nello schema GitHub il partitore è sul nodo P+ del pacco, a monte dell'INA 0x40, e il caricatore va sul BMS: quindi VBATT = P+ e niente errore da shunt. Se il BMS ha porta di carica separata, BAT+ del CN3722 NON coincide con P+ e il partitore va preso dal morsetto JB1.
- INA 0x41 sulla carica (v1.3): VIN± vedono solo la tensione del pacco (max ~12,6 V), nessun problema di margine. Il pannello (Voc ~22 V) va diretto sul CN3722.
- 3,3 V sensori: da LDO U2 su +PI (il pin 1 della Pi non è collegato).
- INA219: VIN± sono sui pin 5 e 6 della stessa fila da 6 (foto confermata, 3,5 mm è solo il morsetto). Usare strip femmina di buona qualità (≥2 A per contatto) per gli INA, piste VIN± da 1,5–2 mm.
- Quote CN3722 ora ricavate dalla foto col calibro (tabella sopra); controllare solo BAT+↔BAT− (5,3 mm stimati) con il calibro.
- Sezione e corrente dei percorsi alta corrente (JB1, JS, pannello): piste larghe/stagnate o fili diretti ai moduli INA; da definire.
- Dimensioni/pin degli INA219 (BME280 già noto: 13×11 mm).
- Verificare che il chip sia davvero un BME280 (con umidità) e non un BMP280: l'immagine dell'annuncio riporta "BMP"; indirizzo atteso 0x76.

- CN3722: Mario conferma passo ≈ 5,1 mm: asola 1,6×2,2 mm con centro a 5,1 mm dal foro tondo (copre 4,8–5,4 mm).

- CN3722 fino al bordo destro (x 49–80): fori M3 sotto il modulo (sollevato sui 4 fili); il PCB poggia sulla stampa 3D con 4 pioli che fanno da distanziale; i pioli sporgono sopra il PCB meno dello spazio sotto il CN3722.

## C1 – posizione (deciso con Mario)
C1 (100 uF, 12 mm alto, THT in piedi) va nello spazio libero a destra del BSS138 (x ~36-48 mm, y ~24-42 mm, tra il BSS138 e il CN3722).
Pista VCC85 -> C1 -> Digispark 5V larga (>= 0,6 mm). D1 e C1b (100n) restano vicino ai pad VCC85 del Digispark.
