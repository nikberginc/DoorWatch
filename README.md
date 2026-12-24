# DoorWatch 👀

I created DoorWatch because my noise-cancelling headphones made it difficult to notice when someone entered my room. The idea was to build a device that would notify me on my PC whenever the door opened, without having to take off my headphones.

<img src="images/BoxOuterLook.jpg" width="200" alt="DoorWatch">

## How it works

DoorWatch uses an Arduino UNO R3, an HC-SR04 ultrasonic sensor, an HC-05 Bluetooth module and a breadboard with the necessary wiring.

The Arduino measures the distance to the door using the ultrasonic sensor. When the distance exceeds 10 cm, the door is considered open. When the distance drops to 8 cm or less, it is considered closed.

The Arduino sends the door state to my PC through Bluetooth. A Python application receives the information and displays a small red square in the top-right corner of the screen for 3.5 seconds, accompanied by a short beep.

Closing the door does not trigger a notification. I designed it this way because I only need to know when someone opens the door, not when they close it afterwards. Once the door is closed, the system is ready to detect the next opening.

## System architecture

```text
HC-SR04 ultrasonic sensor
          ↓
    Arduino UNO R3
          ↓
  HC-05 Bluetooth module
          ↓
 Windows Python application
          ↓
   Visual and audio alert
```

## Hardware

- Arduino UNO R3
- HC-SR04 ultrasonic sensor
- HC-05 Bluetooth module
- 1 kΩ and 2 kΩ resistors
- Breadboard and jumper wires
- USB power supply

## Mechanical design

I designed the enclosure in Autodesk Fusion 360 and printed it in PETG. It houses the Arduino, Bluetooth module, breadboard and ultrasonic sensor.

The design includes dedicated component mounts, a removable sensor holder, an opening for the USB cable and a sliding lid.

Both the editable Fusion 360 design and the STL files are included in this repository.

<img src="hardware/DoorWatch%20-%20Preview.png" width="200" alt="Fusion 360 design">

## Project gallery

<p>
  <img src="images/BoxFront.jpg" width="140" alt="Front view">
  <img src="images/BoxInsideOf.jpg" width="140" alt="Internal electronics">
  <img src="images/BoxSensorLocking.jpg" width="140" alt="Sensor locking mechanism">
  <img src="images/BoxSensorOutsideInside.jpg" width="140" alt="Sensor assembly">
</p>

## Project structure

```text
DoorWatch/
├── DoorWatch/
│   └── DoorWatch.ino
├── hardware/
│   ├── DoorWatch - Editable.f3d
│   ├── DoorWatch - Preview.png
│   ├── 01 DoorWatch - Enclosure.stl
│   ├── 02 DoorWatch - Sensor retainer.stl
│   └── 03 DoorWatch - Lid.stl
├── images/
│   ├── BoxOuterLook.jpg
│   ├── BoxFront.jpg
│   ├── BoxInsideOf.jpg
│   ├── BoxSensorLocking.jpg
│   └── BoxSensorOutsideInside.jpg
├── doorwatch.py
├── requirements.txt
├── Start DoorWatch.cmd
├── Stop DoorWatch.cmd
├── README.md
└── .gitignore
```

Keep the original folder structure when downloading the project. But hardwere and images folders can be removed.

The Arduino sketch is located inside the inner DoorWatch folder. The Python application, requirements and launch scripts are located in the main folder.

The Bluetooth COM port in `doorwatch.py` may need to be changed depending on your computer.

The desktop application is designed for Windows.

## Development

I used ChatGPT Astra 6.3 to assist with development and speed up the process, as my goal was to complete the project within a single day.
