# DoorWatch 👀

I created DoorWatch because my noise-cancelling headphones made it difficult to notice when someone entered my room. The idea was to build a simple device that would notify me on my PC whenever the door opened, without having to take off my headphones.

## How it works

DoorWatch uses an Arduino UNO R3, an HC-SR04 ultrasonic sensor, an HC-05 Bluetooth module and a breadboard with the necessary wiring.

The Arduino powers the sensor and measures the distance to the door. When the measured distance exceeds 10 cm, the door is considered open. When the distance drops to 8 cm or less, it is considered closed. The difference between these thresholds helps prevent unwanted state changes.

The Arduino sends the door state to my PC through Bluetooth. A Python application receives the information and displays a small red square in the top-right corner of the screen, accompanied by a short beep, whenever the door changes from closed to open.

Closing the door does not trigger a notification. I designed it this way because I only need to know when someone opens the door, not when they close it afterwards. Once the door is closed, the system is ready to detect the next opening.

## Mechanical design

I designed the enclosure in Autodesk Fusion 360 and printed it in PETG. It houses the Arduino, Bluetooth module, breadboard and ultrasonic sensor. The design includes a removable sensor holder, an opening for the USB cable and a sliding lid.



## Development

I used ChatGPT to assist with development and save time on the project.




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
The `hardware` folder contains the Fusion 360 design and STL files, while the `images` folder contains photographs of the project.


Keep the original folder structure when downloading the project. The Arduino sketch is located inside the inner `DoorWatch` folder, while the Python application, requirements and launch scripts are located in the main folder. Images and hardwere folders are removeble if you want.

