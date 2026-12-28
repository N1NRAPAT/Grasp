# GRASP NiceGUI simulation

This prototype is isolated from the existing application, firmware, gateway,
camera and machine learning modules. No MQTT, Wi-Fi connection, sensor drivers,
database or motor control is implemented. It reads deterministic synthetic JSON
from disk and is read-only with respect to hardware.

## Run (from repository root)
Use a separate Compose file to avoid starting/modifying existing services:

    docker compose -f compose.gui.yaml up --build

Open http://localhost:8080. Stop with Ctrl+C; restart after changing Python code.
Alternatively, use your existing Python environment with NiceGUI 2.24.2:

    python -m pip install nicegui==2.24.2
    python application/gui/dashboard.py

For local development this binds only to loopback. Do not expose it to public
networks; there is no authentication. For LAN access in a trusted lab, configure
the host and firewall intentionally.

## Data contract
`fixtures/simulated_telemetry.json` includes metadata and 181 samples at 2 s
intervals (0–360 s). One sample is a candidate telemetry envelope: numeric
sequence/elapsed seconds, environment measurements and outer/inner mechanical
axis measurements. The full file is a fixture, not a protocol for sending a
whole file on every measurement. The real Wi-Fi gateway can later provide one
sample at a time using the same fields plus device ID and timestamps negotiated
with the gateway team. Keep the fixture separate from experimental data.

* Humidity: relative humidity in % RH.
* Soil moisture: volumetric water content (% VWC), not raw ADC or sensor-scaled
  percentage. Actual hardware calibration is still required.
* Temperature: °C. CO₂: molar fraction in ppm.
* Speed: rev/min, angle: degrees modulo 360, angular velocity: rad/s.
* Assumed radii: outer 0.10 m, inner 0.06 m; speeds 1.2 and 0.8 rev/min.
  These are demonstration values, not the actual mechanical design.
* Derived angular velocity = 2π × RPM / 60.
* Derived axis centripetal acceleration = r × angular_velocity² (m/s²).
  This is a single-axis scalar at an assumed radius. It is not the combined
  acceleration, a measure of microgravity or a validated physical simulation.
* No plant species, optimal thresholds, or actual measurements are implied.

To regenerate the identical fixture and run validation:

    cd application/gui
    python simulation_data.py
    python -m unittest -v test_simulation_data

Optional server-side GUI interaction test (no browser required):

    python -m pip install pytest pytest-asyncio
    python -m pytest -q test_dashboard.py test_simulation_data.py --asyncio-mode=auto

The dashboard starts with 60 s of displayed history, replays at 2× by default,
stops at the end, and allows pause, step, reset, rate changes and downloading
the fixture. Reset returns to the first sample and pauses.

## Git integration
Suggested branch: `feature/gui`, created from the latest `develop`.
This branch implements the existing empty application/gui/dashboard.py and
adds simulation support. Existing application/main.py, requirements.txt,
Dockerfile and compose.yaml are unchanged. Stage only the GUI-related files.
The dedicated compose.gui.yaml reuses the existing application Dockerfile.
