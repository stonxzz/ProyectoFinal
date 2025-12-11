// Pines
const int PIN_IR_ESTADO = A0;  // IR reflectivo / presencia
const int PIN_IR_DIST   = A1;  // IR de distancia (analógico)  << NUEVO
const int PIN_REED      = 2;   // Puerta
const int PIN_TILT      = 3;   // SW-200D
const int PIN_VIBRO     = 4;   // SW-420

const int IR_UMBRAL = 500;

void setup() {
  Serial.begin(9600);

  pinMode(PIN_REED, INPUT_PULLUP);
  pinMode(PIN_TILT, INPUT_PULLUP);
  pinMode(PIN_VIBRO, INPUT);
  pinMode(PIN_IR_ESTADO, INPUT);
  pinMode(PIN_IR_DIST, INPUT);     // << NUEVO
}

void loop() {
  // Puerta
  int lecturaReed = digitalRead(PIN_REED);
  int puerta = (lecturaReed == LOW) ? 0 : 1;

  // Tilt
  int tiltRaw = digitalRead(PIN_TILT);
  int tilt = (tiltRaw == LOW) ? 1 : 0;

  // Vibración
  int vibra = digitalRead(PIN_VIBRO);

  // IR de presencia (A0)
  int irRaw = analogRead(PIN_IR_ESTADO);
  int irEstado = (irRaw > IR_UMBRAL) ? 1 : 0;

  // IR de distancia (A1)  << NUEVO
  int irDistRaw = analogRead(PIN_IR_DIST);
  // Si quieres puedes dejarlo así (0–1023) o luego mapearlo a “cm”

  Serial.print("{\"t\":");
  Serial.print(millis());
  Serial.print(",\"puerta\":");
  Serial.print(puerta);
  Serial.print(",\"tiltRaw\":");
  Serial.print(tiltRaw);
  Serial.print(",\"tilt\":");
  Serial.print(tilt);
  Serial.print(",\"vibra\":");
  Serial.print(vibra);
  Serial.print(",\"ir_raw\":");
  Serial.print(irRaw);
  Serial.print(",\"ir_estado\":");
  Serial.print(irEstado);
  Serial.print(",\"ir_dist_raw\":");   // << NUEVO CAMPO
  Serial.print(irDistRaw);
  Serial.println("}");

  delay(500);
}
