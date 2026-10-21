# Project 04: Traffic Light Monitor with Audio Alert

## Project Overview

Develop a portable, battery-powered computer vision system that continuously monitors a traffic light via a camera stream, detects transitions from Red to Green, and emits an audible alert. The primary challenge is to minimize energy consumption so the device can operate for extended periods on battery power.

---

## 1. Objectives

| ID | Objective | Priority |
|---|---|---|
| O1 | Capture and process live video from a camera | High |
| O2 | Accurately detect traffic light state (Red / Yellow / Green) | High |
| O3 | Trigger an audio alert on Red → Green transitions | High |
| O4 | Minimize power consumption for battery-powered portability | High |
| O5 | Operate in real-world lighting and weather conditions | Medium |
| O6 | Provide a simple calibration/setup interface | Medium |

---

## 2. System Architecture

```
+----------+     +-------------------+     +------------------+
|  Camera  | --> |  Image Processor  | --> |  State Detector  |
+----------+     +-------------------+     +------------------+
                                                  |
                                                  v
+----------+     +-------------------+     +------------------+
|  Speaker | <-- |  Audio Controller | <-- |  Transition Logic|
+----------+     +-------------------+     +------------------+
                                                  |
                                                  v
                                        +------------------+
                                        |  Power Manager   |
                                        +------------------+
```

---

## 3. Hardware Requirements

| Component | Specification | Purpose |
|---|---|---|
| Main Board | Raspberry Pi Zero 2 W, ESP32-CAM, or Jetson Nano | Low-power compute platform |
| Camera | CSI camera module (e.g., OV5647, IMX219) | Video input |
| Audio Output | Mini speaker or passive buzzer + amplifier | Alert sound |
| Power | Li-Po battery + boost/buck converter | Portable power supply |
| Optional | PIR motion sensor | Wake-on-demand to reduce idle power |

> **Power Budget Target:** < 1 W average consumption; > 8 hours runtime on a 3000 mAh 3.7 V battery.

### 3.1 Software-Only / Classroom Setup (No Hardware Purchase Required)

This project can be completed entirely in software without buying dedicated hardware:

| Component | Classroom Alternative |
|---|---|
| Camera | Laptop webcam, USB webcam, or phone camera streamed via DroidCam / Iriun / IP Webcam |
| Traffic Light Source | Second monitor, TV, or phone screen displaying traffic light sequences; or pre-recorded videos |
| Audio Output | Laptop speakers or headphones |
| Power Measurement | Software profilers: `powerstat` / `powertop` (Linux), `powermetrics` (macOS), Intel Power Gadget / `powercfg` (Windows) |

**Approach:**
1. Point your webcam at a screen playing traffic light footage (or use a video file as input).
2. Implement the same detection pipeline (ROI, HSV masking, state machine, audio alert).
3. Demonstrate energy savings by profiling CPU wattage and utilization before/after optimizations such as frame-rate reduction, resolution downsampling, and ROI-only processing.

---

## 4. Software Stack

| Layer | Technology |
|---|---|
| OS | Raspberry Pi OS Lite (headless) or FreeRTOS (ESP32) |
| Language | Python 3 / C++ |
| Vision | OpenCV, optionally TensorFlow Lite for robust detection |
| Audio | Pygame / simpleaudio (Python) or PWM buzzer (C++) |
| Power Mgmt | Linux `sysfs` governors, CPU frequency scaling, display-off |

---

## 5. Image Processing Pipeline

### 5.1 Capture
- Resolution: 320×240 or 640×480 (reduce data for speed & power)
- Frame rate: 5–10 FPS (sufficient for traffic-light monitoring)
- Format: YUV or RGB

### 5.2 Region of Interest (ROI)
- Allow user to define/calibrate the traffic-light bounding box on first run.
- Process only the ROI to reduce compute.

### 5.3 Color Detection
1. Convert ROI to HSV color space.
2. Apply color masks for Red, Yellow, and Green using tuned thresholds.
3. Morphological operations (erosion/dilation) to remove noise.
4. Count non-zero pixels per mask.
5. Classify state by the dominant mask.

### 5.4 Robustness Enhancements
- Brightness/contrast normalization (histogram equalization).
- Temporal filtering: maintain a state history buffer (e.g., last 5 frames) and use majority voting to reject single-frame flickers.
- Day/night auto-exposure handling.

---

## 6. State Machine & Transition Logic

```
States: UNKNOWN → RED → YELLOW → GREEN → RED → ...

Transition of interest: RED → GREEN

On detected transition:
    1. Debounce (require 3 consecutive GREEN classifications).
    2. Trigger audio alert.
    3. Log timestamp (optional).
    4. Enter cooldown (e.g., 5 s) to prevent repeated alerts.
```

---

## 7. Audio Alert

- Pre-recorded WAV or synthesized tone (1 kHz beep, 500 ms).
- Play via onboard PWM, DAC, or amplified speaker.
- Volume adjustable via configuration.

---

## 8. Energy Optimization Strategies

| Strategy | Implementation | Expected Savings |
|---|---|---|
| **Frame-rate throttling** | Capture at 5–10 FPS instead of 30 FPS | ~60 % camera + CPU |
| **ROI processing** | Process only the traffic-light region | ~50 % per-frame compute |
| **CPU frequency scaling** | Set `ondemand` or `conservative` governor; cap max freq | ~30 % idle + active |
| **Sleep between frames** | `usleep()` / `time.sleep()` when no motion | Significant idle reduction |
| **Wake-on-motion (optional)** | PIR sensor wakes system; camera off when idle | ~80 % standby |
| **Headless operation** | Disable HDMI, GUI, Bluetooth, Wi-Fi (if not needed) | ~0.5 W |
| **Efficient model** | Use traditional CV (HSV masking) instead of deep learning | Avoids GPU/TPU draw |
| **Compile hot paths** | Cython or C++ for pixel loops | Faster = shorter wake time |

---

## 9. Implementation Phases

### Phase 1: Prototype (Week 1)
- [ ] Set up dev board and camera.
- [ ] Implement basic video capture and display.
- [ ] Implement HSV color masking for R/Y/G.
- [ ] Manual calibration of ROI and thresholds.

### Phase 2: Detection & Alert (Week 2)
- [ ] Build state machine with temporal filtering.
- [ ] Integrate audio playback on Red → Green.
- [ ] Test under varied lighting.
- [ ] Add configuration file for thresholds, ROI, and volume.

### Phase 3: Power Optimization (Week 3)
- [ ] Profile power consumption with a USB meter.
- [ ] Implement frame-rate control and sleep logic.
- [ ] Disable unused peripherals.
- [ ] Optional: add PIR wake-on-motion.

### Phase 4: Packaging & Testing (Week 4)
- [ ] Design/print enclosure (battery, board, camera, speaker).
- [ ] Field test at real traffic light (or simulated setup).
- [ ] Document setup, calibration, and power figures.
- [ ] Deliver final codebase and demo video.

---

## 10. Testing Plan

| Test | Method | Pass Criteria |
|---|---|---|
| Color accuracy | Hold colored cards in ROI | > 95 % correct classification |
| Transition detection | Simulate light change with screen/video | Alert fires within 1 s of true transition |
| False-positive rate | Run 30 min with no state change | Zero false alerts |
| Power consumption | Inline USB power meter | < 1 W average; > 8 h on battery |
| Environmental | Test at dawn, noon, dusk, night | Detection remains stable |

---

## 11. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Sun glare / backlight | Missed detections | Use polarizing filter; temporal smoothing |
| LED flicker (PWM) | Unstable color readings | Longer exposure or frame averaging |
| Battery dies quickly | Poor portability | Aggressive sleep; larger battery; power profiling |
| Multiple traffic lights | Confusion | Strict ROI calibration; reject secondary blobs |
| Rain / snow on lens | Obscured view | Optional wiper or periodic cleaning alert |

---

## 12. Deliverables

1. Source code repository with modular Python/C++ modules.
2. `README.md` with hardware list, wiring diagram, and setup instructions.
3. Calibration utility script (`calibrate.py`).
4. Power profiling report (`power-report.md`).
5. Demo video showing real-time operation and alert.

---

## 13. Future Enhancements

- Wireless status logging (Wi-Fi / BLE) to a phone app.
- Solar panel trickle charging.
- On-device model upgrade to YOLO / MobileNet for arbitrary traffic-light detection without ROI calibration.
- Multi-light support (intersections with multiple signals).
