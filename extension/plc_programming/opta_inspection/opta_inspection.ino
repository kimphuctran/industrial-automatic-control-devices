// Arduino Opta front-panel inspection exercise.
#include "inspection.hpp"

inspection::Inspector station;

struct Package {
    int32_t mass_g;
    bool quality_ok;
};
const Package samples[] = {{990, true}, {1000, false}, {1011, true}, {1010, true}};
unsigned sample_index = 0;
unsigned long last_scan_ms = 0;
unsigned long last_change_ms = 0;
bool raw_present = false;
bool stable_present = false;

void setup() {
    pinMode(BTN_USER, INPUT);
    pinMode(LED_D0, OUTPUT);
    pinMode(LED_D1, OUTPUT);
    digitalWrite(LED_D0, LOW);
    digitalWrite(LED_D1, LOW);
    raw_present = digitalRead(BTN_USER) == LOW;
    stable_present = raw_present;
    last_change_ms = last_scan_ms = millis();
}

void loop() {
    const unsigned long now = millis();
    if (now - last_scan_ms < 10) return;
    last_scan_ms = now;

    const bool pressed = digitalRead(BTN_USER) == LOW;
    if (pressed != raw_present) {
        raw_present = pressed;
        last_change_ms = now;
    }
    if (now - last_change_ms >= 30) stable_present = raw_present;

    const Package sample = samples[sample_index];
    const auto result = station.scan(true, stable_present, sample.quality_ok, sample.mass_g);
    if (result.event != inspection::NoEvent) {
        digitalWrite(LED_D0, result.event == inspection::Accept ? HIGH : LOW);
        digitalWrite(LED_D1, result.event == inspection::Review ? HIGH : LOW);
        sample_index = (sample_index + 1) % (sizeof(samples) / sizeof(samples[0]));
    }
}
