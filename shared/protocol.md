# Planned communication (not implemented)
- ESP32 -> Pi: TCP port 9001, newline-delimited JSON.
- PC -> Pi: TCP port 9000, newline-delimited JSON; bidirectional commands.
- Images: separate HTTP endpoint, to be defined.
- Motor control remains local on ESP32; network loss must not block it.
- Define timestamps, sequence IDs, acknowledgements, reconnect and buffering before integration.
- Use a trusted private LAN; authentication is not implemented.
