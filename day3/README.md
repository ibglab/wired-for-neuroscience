# Day 3 — Digital devices, feedback, and communication

Digital sensors, the I²C bus and a motion sensor, WiFi — and then choosing
your final project.

Programs marked *(starter)* are in [`../starter/`](../starter/). Drawings are in
[`figures/`](figures/).

| Session | Program | What it does | Figures |
|---------|---------|--------------|---------|
| D3S2 Digital sensors — environment | [`d2-08-dht11.py`](d2-08-dht11.py) | Reads a DHT11 temperature/humidity module on GPIO13 every 2 s and builds a 10-reading repeatability table | [schematic](figures/d2-08-dht11-schematic.png) · [wiring](figures/d2-08-dht11-wiring.png) |
| D3S2 Digital sensors — distance | [`d2-09-hcsr04.py`](d2-09-hcsr04.py) | Measures distance with an HC-SR04 (TRIG 17, ECHO 18) and builds a repeatability table against a fixed target | [schematic](figures/d2-09-hcsr04-schematic.png) · [wiring](figures/d2-09-hcsr04-wiring.png) |
| D3S3 I²C & IMU intro | `i2c_scan.py` *(starter)* | Scans the bus and reports the MPU6050's address | [schematic](../starter/figures/4-i2c_scan-schematic.png) · [wiring](../starter/figures/4-i2c_scan-wiring.png) |
| MPU6050 build | [`d3-02-mpu6050.py`](d3-02-mpu6050.py) | Reads acceleration and rotation, then classifies posture: flat, tilted, nose up/down, or moving | [schematic](figures/d3-02-mpu6050-schematic.png) · [wiring](figures/d3-02-mpu6050-wiring.png) |
| D3S7 WiFi communication | `wifi_webserver.py` *(starter)* | Joins the workshop WiFi and serves a web page with a live sensor reading | [schematic](../starter/figures/6-wifi_webserver-schematic.png) · [wiring](../starter/figures/6-wifi_webserver-wiring.png) |
| Extra: closed loop | [`d3-05-closed-loop.py`](d3-05-closed-loop.py) | Sensor threshold → LED, tone and servo gate. The sensor → event rule → actuator pattern your project will use | [schematic](figures/d3-05-closed-loop-schematic.png) · [wiring](figures/d3-05-closed-loop-wiring.png) |

File names keep the numbering of the instructor's master copy, so the two
digital-sensor programs are called `d2-…` even though they're used on Day 3.

## Before you wire the HC-SR04

The HC-SR04 runs on **5 V** and its ECHO pin outputs 5 V. The ESP32-S3's pins
are **not 5 V tolerant**. ECHO must go through the 1 kΩ / 2 kΩ divider shown in
the drawing and in the comment at the top of `d2-09-hcsr04.py`. Power the
module from the separate 5 V supply, with its ground joined to the ESP32's.

## WiFi

Fill in `SSID` and `PASSWORD` at the top of `wifi_webserver.py` with the network
details the instructors give you. When it connects, the board prints its IP
address — open `http://<that address>` in a browser on the same network.

## Closed loop and servos

`d3-05-closed-loop.py` ships with `USE_SERVO = False`. Only set it to `True`
once your servo is powered from the 5 V supply with grounds joined.

## Concepts you'll meet today

- Digital sensors with their own protocols (DHT11 one-wire, HC-SR04 pulse timing)
- Repeatability: how much a reading moves when the world doesn't
- I²C: two shared wires, addresses, and why a missing ground breaks everything
- What an accelerometer and a gyroscope actually measure
- The network as an output channel
- Measurement validity: resolution, drift, latency, false positives/negatives
