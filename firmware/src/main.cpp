#include <Arduino.h>

void setup() {
    Serial.begin(115200);
    Serial.println("Grasp firmware ready");
}

void loop() {
    delay(1000);
    Serial.println("Heartbeat");
}
