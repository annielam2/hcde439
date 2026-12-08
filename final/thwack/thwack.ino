/*
  Thwack: air-percussion toy (Arduino side)

  Swipe a hand over the ultrasonic sensor -> drum hit
  Shake the box (MPU-6500 accelerometer)  -> cymbal crash

  On every hit the Arduino:
    1. flashes the white 12V LED strip (switched by an IRLZ44N MOSFET)
    2. sets the RGB LED to that hit's color
    3. sends "DRUM" or "CRASH" over USB serial, so the p5.js page
       (thwack-web) plays the matching MP3 on the laptop

  Wiring:
    D7          HC-SR04 TRIG
    D8          HC-SR04 ECHO           (HC-SR04 VCC -> 5V, GND -> GND)
    A4 / A5     MPU-6500 SDA / SCL     (VCC -> 3.3V, NOT 5V; GND -> GND)
                (board is labeled MPU-9250/6500/9255; WHO_AM_I read 0x70 = MPU-6500)
    D9          220 ohm -> MOSFET gate, 10k ohm gate -> GND
                MOSFET drain -> strip "-", source -> GND, strip "+" -> 12V
    D5/D6/D10   RGB LED red/green/blue, each through a 220 ohm resistor
  Power: 12V adapter into the Uno's barrel jack (shares its 12V with the strip)
         + USB to the laptop for serial. All grounds tied together.
*/

#include <Wire.h>

// ---------- Pins ----------
const int TRIG_PIN = 7;
const int ECHO_PIN = 8;
const int STRIP_PIN = 9;   // PWM pin, so the strip can fade
const int RED_PIN = 5;     // PWM
const int GREEN_PIN = 6;   // PWM
const int BLUE_PIN = 10;   // PWM

// Set to true if your RGB LED's long leg goes to 5V (common anode)
const bool COMMON_ANODE = false;

// ---------- Accelerometer ----------
const int MPU_ADDR = 0x68;  // default I2C address (AD0 left unconnected)

// ---------- Tuning (adjust while testing) ----------
const int HIT_DISTANCE_CM = 15;             // hand closer than this = swipe
const unsigned long PING_INTERVAL_MS = 40;  // let old echoes die out between pings
const unsigned long DRUM_COOLDOWN_MS = 120; // ignore re-triggers right after a hit
const long SHAKE_THRESHOLD = 18000;         // total change in raw accel between reads
const unsigned long ACCEL_INTERVAL_MS = 20;
const unsigned long CRASH_COOLDOWN_MS = 400;

// Set to true to print sensor values in the Serial Monitor while tuning.
// Turn it back off before using the p5 page.
const bool DEBUG = false;

// ---------- State ----------
bool handPresent = false;
unsigned long lastPing = 0, lastDrum = 0;
unsigned long lastAccelRead = 0, lastCrash = 0;
int16_t prevAx = 0, prevAy = 0, prevAz = 0;

enum Effect { NONE, POP, STROBE };
Effect effect = NONE;
unsigned long effectStart = 0;

// Function declarations (defined below loop)
void drumHit(unsigned long now);
void crash(unsigned long now);
void updateStrip(unsigned long now);
int readDistanceCm();
int16_t read16();
void readAccel(int16_t &ax, int16_t &ay, int16_t &az);
void setRGB(int r, int g, int b);

void setup() {
  Serial.begin(9600);  // must match BAUD_RATE in thwack-web/sketch.js

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(STRIP_PIN, OUTPUT);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  analogWrite(STRIP_PIN, 0);
  setRGB(0, 0, 0);

  // Wake the MPU-6500 (it starts in sleep mode)
  Wire.begin();
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x6B);  // PWR_MGMT_1 register
  Wire.write(0);     // 0 = awake
  Wire.endTransmission(true);
  readAccel(prevAx, prevAy, prevAz);
}

void loop() {
  unsigned long now = millis();

  // --- Swipe detection: trigger once when a hand ENTERS range ---
  if (now - lastPing >= PING_INTERVAL_MS) {
    lastPing = now;
    int d = readDistanceCm();
    bool near = (d > 0 && d < HIT_DISTANCE_CM);
    if (DEBUG) { Serial.print("cm: "); Serial.println(d); }
    if (near && !handPresent && now - lastDrum >= DRUM_COOLDOWN_MS) {
      drumHit(now);
      lastDrum = now;
    }
    handPresent = near;  // hand must leave range before it can hit again
  }

  // --- Shake detection: a big sudden change in acceleration ---
  if (now - lastAccelRead >= ACCEL_INTERVAL_MS) {
    lastAccelRead = now;
    int16_t ax, ay, az;
    readAccel(ax, ay, az);
    long change = labs((long)ax - prevAx) + labs((long)ay - prevAy) + labs((long)az - prevAz);
    prevAx = ax; prevAy = ay; prevAz = az;
    if (DEBUG) { Serial.print("shake: "); Serial.println(change); }
    if (change > SHAKE_THRESHOLD && now - lastCrash >= CRASH_COOLDOWN_MS) {
      crash(now);
      lastCrash = now;
    }
  }

  updateStrip(now);
}

// ---------- Hits ----------
void drumHit(unsigned long now) {
  Serial.println("DRUM");
  setRGB(0, 80, 255);  // blue
  effect = POP;
  effectStart = now;
}

void crash(unsigned long now) {
  Serial.println("CRASH");
  setRGB(255, 140, 0);  // gold
  effect = STROBE;
  effectStart = now;
}

// Runs every loop so the light effects never block sensing (no delay())
void updateStrip(unsigned long now) {
  unsigned long t = now - effectStart;
  if (effect == POP) {
    // drum: full brightness, fading out over 150 ms
    if (t >= 150) { analogWrite(STRIP_PIN, 0); effect = NONE; }
    else analogWrite(STRIP_PIN, 255 - (t * 255 / 150));
  } else if (effect == STROBE) {
    // crash: 4 flashes, 50 ms on / 50 ms off
    if (t >= 400) { analogWrite(STRIP_PIN, 0); effect = NONE; }
    else analogWrite(STRIP_PIN, ((t / 50) % 2 == 0) ? 255 : 0);
  }
}

// ---------- Sensors ----------
// Distance in cm, or -1 if nothing within about 1 m
int readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long us = pulseIn(ECHO_PIN, HIGH, 6000);  // 6 ms timeout keeps the loop fast
  if (us == 0) return -1;
  return us / 58;  // sound takes ~58 us to go 1 cm and back
}

// Reads one 16-bit value (high byte first) from the I2C buffer
int16_t read16() {
  int16_t hi = Wire.read();
  int16_t lo = Wire.read();
  return (hi << 8) | (lo & 0xFF);
}

void readAccel(int16_t &ax, int16_t &ay, int16_t &az) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(0x3B);  // ACCEL_XOUT_H, first of the 6 accel bytes
  Wire.endTransmission(false);
  Wire.requestFrom(MPU_ADDR, 6, true);
  ax = read16();
  ay = read16();
  az = read16();
}

// ---------- RGB LED ----------
void setRGB(int r, int g, int b) {
  if (COMMON_ANODE) { r = 255 - r; g = 255 - g; b = 255 - b; }
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}
