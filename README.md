# DoorWatch

A wireless door monitoring prototype combining Arduino firmware, ultrasonic distance sensing, Bluetooth serial communication and a Windows desktop alert application.

## Overview

DoorWatch detects when a previously closed door opens and displays a red square in the top-right corner of the primary screen for 3.5 seconds, accompanied by a short beep. It runs in the background without taking keyboard focus.

## Features

- HC-SR04 ultrasonic distance sensing with hysteresis and three-sample confirmation.
- HC-05 Bluetooth serial communication at 9600 baud.
- Silent startup and automatic serial reconnection attempts.
- Windows desktop alerts using Python, Tkinter and PySerial.
- Start and stop scripts with automatic Python environment setup.

## System architecture

```mermaid
flowchart TD
    A[HC-SR04 ultrasonic sensor] --> B[Arduino Uno R3]
    B --> C[HC-05 Bluetooth module]
    C --> D[Windows Python application]
    D --> E[Visual and audio alert]
```

## Hardware

| Component | Purpose |
| --- | --- |
| Arduino Uno R3 | Sensor processing and state detection |
| HC-SR04 | Distance measurement |
| HC-05 | Wireless serial link |
| 1 kΩ and 2 kΩ resistors | Voltage divider for HC-05 RXD |
| Breadboard and jumper wires | Electrical connections |
| USB power supply | Arduino power |

## Detection logic

The firmware samples approximately every 100 ms. Three consecutive qualifying measurements are required to confirm a new state.

| Distance | Interpretation |
| --- | --- |
| ≤ 8 cm | Closed candidate |
| > 8 cm and ≤ 10 cm | Retain confirmed state |
| > 10 cm or no echo | Open candidate |

Confirmed states are transmitted on changes and approximately every 500 ms. The desktop application alerts only on a CLOSED-to-OPEN transition.

## Mechanical design

The project includes a custom enclosure designed in Autodesk Fusion 360, with component mounts, a removable sensor retainer, USB access and a sliding lid. CAD files and project photographs are planned additions to this repository.

## Getting started

See the [installation, wiring and troubleshooting guide](docs/installation.md) for complete instructions.

1. Wire the modules and upload `firmware/DoorWatch/DoorWatch.ino` using Arduino IDE.
2. Pair the HC-05 with Windows and verify its outgoing COM port. Change `PORT` in `software/doorwatch.py` if it is not COM8.
3. Install Python 3 with Tkinter and pip.
4. Open `software/` and run `Start DoorWatch.cmd`. Run `Stop DoorWatch.cmd` to stop monitoring.

## Repository structure

- `firmware/` — Arduino sketch.
- `software/` — Windows application, dependencies and launch scripts.
- `docs/` — Wiring, installation and troubleshooting instructions.

## Limitations

- The desktop application is Windows-specific.
- A missing ultrasonic echo is interpreted as an open door, including when alignment or sensor faults cause missing readings.
- Openings during Bluetooth disconnection cannot be recovered.
- Bluetooth reconnection reliability depends on the module and Windows serial driver. The system is a prototype, not a certified security alarm.
