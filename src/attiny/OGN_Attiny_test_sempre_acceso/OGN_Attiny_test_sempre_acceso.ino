// OGN Solar Receiver - ATtiny85 Digispark - TEST "sempre acceso" (6 dic 2026)
// Solo per prove in laboratorio: tiene il MOSFET chiuso senza leggere il DS3231 (nessun I2C).
// Resta la protezione batteria: spegne sotto ~9,6 V (soglia 295) e riaccende sopra ~11,4 V (soglia 350).
// NON usare all'aperto: la stazione non si spegne piu la sera da sola. Dopo la prova rimettere la v1.7.5.

#define RELAY_PIN         1      // P1 = comando MOSFET (HIGH = acceso)
#define BATT_PIN          A2     // P4 = partitore batteria
#define SOGLIA_BATT_MIN   295    // ~9,6 V spegne
#define SOGLIA_BATT_ON    350    // ~11,4 V riaccende

bool acceso = false;

int leggiADC() {
  long somma = 0;
  for (int i = 0; i < 5; i++) {
    somma += analogRead(BATT_PIN);
    delay(10);
  }
  return somma / 5;
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BATT_PIN, INPUT);
  digitalWrite(RELAY_PIN, LOW);
  delay(500);
}

void loop() {
  int adc = leggiADC();
  if (acceso && adc < SOGLIA_BATT_MIN) acceso = false;
  else if (!acceso && adc >= SOGLIA_BATT_ON) acceso = true;
  digitalWrite(RELAY_PIN, acceso ? HIGH : LOW);
  delay(1000);
}
