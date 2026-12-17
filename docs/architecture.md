# System architecture

ESP32 → Wi-Fi → Raspberry Pi 4 → Wi-Fi → Main PC.

Motor feedback stays local to the ESP32. Raspberry Pi handles forwarding, buffering and camera acquisition. Main PC handles GUI and analysis.
