#include <Adafruit_NeoPixel.h>

// ===========================
// LED STRIP SETTINGS
// ===========================
#define LED_PIN     6
#define NUM_LEDS    10          // Keep >=10 if using a USB power bank that sleeps
#define BRIGHTNESS  180         // <-- CHANGE: 0-255

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

// ===========================
// PIEZO PINS (3 zones)
// Zone mapping suggestion:
// A0 = TOP, A1 = MIDDLE, A2 = BOTTOM
// ===========================
#define PIEZO_TOP    A0
#define PIEZO_MID    A1
#define PIEZO_BOT    A2

// ===========================
// SENSITIVITY (per zone)
// Raise a threshold if that zone triggers too easily.
// Lower it if you have to hit too hard.
// ===========================
int THRESH_TOP = 90;     // <-- CHANGE sensitivity for TOP zone
int THRESH_MID = 90;     // <-- CHANGE sensitivity for MIDDLE zone
int THRESH_BOT = 90;     // <-- CHANGE sensitivity for BOTTOM zone

// ===========================
// HIT DETECTION / FILTERING
// ===========================
int SAMPLE_WINDOW_MS = 25;   // <-- CHANGE: capture peak for this long after trigger
int COOLDOWN_MS      = 200;  // <-- CHANGE: ignore hits for this long after a hit
int MIN_LEAD         = 20;   // <-- CHANGE: winner must beat runner-up by this much
bool DEBUG_SERIAL    = true; // <-- CHANGE: set false to stop printing

unsigned long lastHitMs = 0;

// Zone colors (change these however you want)
uint32_t COLOR_TOP;      // e.g., Blue
uint32_t COLOR_MID;      // e.g., Green
uint32_t COLOR_BOT;      // e.g., Purple
uint32_t COLOR_INVALID;  // Red for "not confident" / outside / ambiguous

void setup() {
  Serial.begin(9600);

  strip.begin();
  strip.setBrightness(BRIGHTNESS);
  strip.clear();
  strip.show();

  // Define colors (RGB)
  COLOR_TOP     = strip.Color(0, 0, 255);     // TOP = Blue
  COLOR_MID     = strip.Color(0, 255, 0);     // MID = Green
  COLOR_BOT     = strip.Color(160, 0, 255);   // BOT = Purple
  COLOR_INVALID = strip.Color(255, 0, 0);     // INVALID = Red

  if (DEBUG_SERIAL) {
    Serial.println("READY: 3-zone piezo -> color mapping");
    Serial.println("A0=TOP (Blue), A1=MID (Green), A2=BOT (Purple)");
    Serial.println("Ambiguous/weak hits -> Red");
  }
}

void loop() {
  unsigned long now = millis();
  if (now - lastHitMs < (unsigned long)COOLDOWN_MS) {
    delay(5);
    return;
  }

  int vTop = analogRead(PIEZO_TOP);
  int vMid = analogRead(PIEZO_MID);
  int vBot = analogRead(PIEZO_BOT);

  if (DEBUG_SERIAL) {
    Serial.print("TOP="); Serial.print(vTop);
    Serial.print("  MID="); Serial.print(vMid);
    Serial.print("  BOT="); Serial.println(vBot);
  }

  // Quick trigger check: any zone exceeds its threshold?
  bool triggered =
    (vTop > THRESH_TOP) ||
    (vMid > THRESH_MID) ||
    (vBot > THRESH_BOT);

  if (!triggered) {
    delay(5);
    return;
  }

  // Capture peaks over a short window (winner-takes-all)
  int pTop = vTop, pMid = vMid, pBot = vBot;
  unsigned long tStart = millis();

  while (millis() - tStart < (unsigned long)SAMPLE_WINDOW_MS) {
    int rTop = analogRead(PIEZO_TOP);
    int rMid = analogRead(PIEZO_MID);
    int rBot = analogRead(PIEZO_BOT);

    if (rTop > pTop) pTop = rTop;
    if (rMid > pMid) pMid = rMid;
    if (rBot > pBot) pBot = rBot;

    delay(1);
  }

  // Decide which zone won, or invalid if ambiguous
  int zone = winnerZone(pTop, pMid, pBot);

  lastHitMs = millis();

  if (DEBUG_SERIAL) {
    Serial.print("PEAKS  TOP="); Serial.print(pTop);
    Serial.print(" MID="); Serial.print(pMid);
    Serial.print(" BOT="); Serial.println(pBot);

    Serial.print("ZONE = "); Serial.println(zone);
  }

  if (zone == 0) {
    flashAll(COLOR_TOP, 150);
  } else if (zone == 1) {
    flashAll(COLOR_MID, 150);
  } else if (zone == 2) {
    flashAll(COLOR_BOT, 150);
  } else {
    // ambiguous or too weak relative to thresholds
    flashAll(COLOR_INVALID, 150);
  }
}

// ------------------------------------------------------------
// winnerZone:
// returns 0=TOP, 1=MID, 2=BOT, -1=INVALID/AMBIGUOUS
// Conditions:
//  - winner must exceed its own threshold
//  - winner must beat 2nd place by MIN_LEAD
// ------------------------------------------------------------
int winnerZone(int pTop, int pMid, int pBot) {
  int vals[3] = {pTop, pMid, pBot};

  // Find max index
  int maxIdx = 0;
  for (int i = 1; i < 3; i++) {
    if (vals[i] > vals[maxIdx]) maxIdx = i;
  }

  // Find second-best
  int secondIdx = (maxIdx == 0) ? 1 : 0;
  for (int i = 0; i < 3; i++) {
    if (i == maxIdx) continue;
    if (vals[i] > vals[secondIdx]) secondIdx = i;
  }

  // Must exceed its own threshold
  if (maxIdx == 0 && vals[0] <= THRESH_TOP) return -1;
  if (maxIdx == 1 && vals[1] <= THRESH_MID) return -1;
  if (maxIdx == 2 && vals[2] <= THRESH_BOT) return -1;

  // Must be clearly stronger than runner-up
  if (vals[maxIdx] - vals[secondIdx] < MIN_LEAD) return -1;

  return maxIdx;
}

// ------------------------------------------------------------
// Flash all LEDs a single color
// ------------------------------------------------------------
void flashAll(uint32_t color, int msOn) {
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, color);
  }
  strip.show();
  delay(msOn);

  strip.clear();
  strip.show();
}
