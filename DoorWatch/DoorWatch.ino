// DoorWatch | Arduino Uno R3
#include <SoftwareSerial.h>

const byte TRIG_PIN = 9;
const byte ECHO_PIN = 10;
SoftwareSerial bluetooth(2, 3);  // Uno RX, TX. Divide D3 down to HC-05 RXD.

const unsigned long SAMPLE_MS = 100;
const unsigned long REPORT_MS = 500;
const unsigned long TIMEOUT_US = 30000;
const byte REQUIRED = 3;
// HC-SR04 round-trip time in microseconds per cm. Compare before rounding.
const unsigned long US_PER_CM = 58;

enum DoorState { UNKNOWN, CLOSED, OPEN };
DoorState confirmed = UNKNOWN;
DoorState candidate = UNKNOWN;
byte count = 0;
unsigned long lastSample = 0;
unsigned long lastReport = 0;

unsigned long measureEcho() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  return pulseIn(ECHO_PIN, HIGH, TIMEOUT_US);
}

bool updateDoor(unsigned long echo) {
  DoorState reading = UNKNOWN;
  if (echo == 0 || echo > 10 * US_PER_CM) reading = OPEN;
  else if (echo <= 8 * US_PER_CM) reading = CLOSED;

  // The hysteresis band holds the confirmed state and breaks a pending run.
  if (reading == UNKNOWN || reading == confirmed) {
    candidate = UNKNOWN;
    count = 0;
    return false;
  }
  if (reading != candidate) {
    candidate = reading;
    count = 0;
  }
  if (++count < REQUIRED) return false;
  confirmed = candidate;
  candidate = UNKNOWN;
  count = 0;
  return true;
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  Serial.begin(115200);
  bluetooth.begin(9600);
  Serial.println(F("DoorWatch starting"));
  bluetooth.println(F("READY"));  // Reset the baseline if the radio stayed on.
}

void loop() {
  const unsigned long now = millis();
  if (now - lastSample < SAMPLE_MS) return;
  lastSample = now;
  const unsigned long echo = measureEcho();
  const bool changed = updateDoor(echo);

  if (confirmed != UNKNOWN && (changed || now - lastReport >= REPORT_MS)) {
    bluetooth.println(confirmed == OPEN ? F("OPEN") : F("CLOSED"));
    lastReport = now;
  }

  if (echo == 0) Serial.print(F("no echo"));
  else {
    Serial.print(echo / 58.0, 2);
    Serial.print(F(" cm"));
  }
  Serial.print(F("  state="));
  if (confirmed == UNKNOWN) Serial.print(F("UNKNOWN"));
  else Serial.print(confirmed == OPEN ? F("OPEN") : F("CLOSED"));
  Serial.print(F("  pending="));
  Serial.println(count);
}
