# Grasp — configured development scaffold

## Mac setup
Install VS Code, PlatformIO IDE extension, Docker Desktop and Git. Open `grasp.code-workspace`. Start Docker Desktop.

### Firmware
The PlatformIO project is already initialised in `firmware/`. Assumes classic ESP32 Dev Module (ESP32-WROOM-32), Arduino framework. Change board ID if using another model. In PlatformIO terminal, from repository root:

```sh
cd firmware
pio run
pio run -t upload
pio device monitor -b 115200
```
If pio is not in your PATH, use the PlatformIO IDE terminal or its Build/Upload/Monitor buttons. USB upload is native on Mac. The firmware only prints a heartbeat; it does not drive any pins.

### Mac Docker
From repository root:
```sh
docker compose config
docker compose --profile simulation up --build
```
Open http://localhost:8000. This is a setup-check page, not a working dashboard. Simulator only starts a placeholder process. Stop with Ctrl+C and `docker compose --profile simulation down`. Source is bind-mounted; restart services after editing Python (`docker compose restart application`). Rebuild after dependency changes.

### Pi 4
Use Raspberry Pi OS Lite 64-bit, enable SSH, install Docker Engine and Compose plugin for the OS, clone/copy this repository. From the repository root on the Pi:
```sh
docker compose -f compose.pi.yaml config
docker compose -f compose.pi.yaml up --build -d
docker compose -f compose.pi.yaml logs -f
```
Gateway reserves ports 9000 and 9001 but does not yet listen. Keep Pi and Mac on a trusted private network. For hardware mode later, set GATEWAY_HOST to the Pi LAN IP in your Mac `.env` and run `docker compose up --build`. Camera remains native on Pi; Picamera2 setup deferred until camera model is known.

### Collaboration
Commit this scaffold, use feature branches, do not commit `.env`, credentials, generated data or `.pio`. Python base images are multi-architecture; no forced AMD64 emulation. Direct dependency and PlatformIO platform versions pinned; transitive Python dependencies not yet locked. No MQTT or ROS2.

### Validation
Configuration scaffold only. Docker builds and hardware upload must be checked on your machines. No motor control, networking, camera, data collection or real simulator implemented.

## Image processing and ML environment

The separate `machine_learning` Docker service provides NumPy, headless OpenCV,
pandas, scikit-learn and Matplotlib for PC-side analysis and future training.
It uses the existing Python 3.11 base and supports ARM64 and AMD64 base images.
PyTorch/torchvision are deferred until a deep-learning model is needed.
This service is a command-line environment, not a running model or web service.

```sh
docker compose --profile ml run --build --rm machine_learning
# Interactive Python:
docker compose --profile ml run --rm machine_learning python
# Run your future training script:
# docker compose --profile ml run --rm machine_learning python training/train.py
```

Code goes in `machine_learning/`; shared experimental images and measurements
are available at `/data` in the container. Save results there to persist them.
Matplotlib uses the non-interactive Agg backend: save figures to files.
OpenCV uses `import cv2`; the headless package does not provide `cv2.imshow`.
Direct versions are pinned; transitive dependencies are not fully locked.

### Native Raspberry Pi image libraries

On the Pi, install OpenCV and NumPy independently of the PC ML environment:

```sh
bash camera/setup.sh
# Only if using a supported Raspberry Pi CSI camera:
bash camera/setup.sh --picamera2
```

Picamera2 stays native with the Raspberry Pi OS camera stack. For a native camera
virtual environment, use `python3 -m venv --system-site-packages camera/.venv`
to access the OS-installed libraries. Do not pip-install another OpenCV package
into that environment. USB-camera use does not require Picamera2. Camera capture
and plant analysis are still unimplemented; these changes prepare dependencies.
