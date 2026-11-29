# Wired for Neuroscience

Course materials for the ESP32 workshop *Neuroscience Lab Instruments Crafting* — a one-week, hands-on
course in which pairs of neuroscience students build small lab instruments
on an **ESP32-S3** board programmed in **MicroPython**.

This repository has everything you need to download: the setup guide,
the week's schedule, and every program used in Days 1–3, each with a schematic
and a breadboard drawing.

## Quick start

1. **Before Day 1:** set up your laptop by following [`SETUP.md`](SETUP.md) (about 20–30 minutes).
2. **Get the files:** click the green **Code** button at the top of this page →
   **Download ZIP**, and unzip it somewhere you can find it. (If you use git:
   `git clone https://github.com/ibglab/wired-for-neuroscience.git`.)
3. **Open the folder in VS Code:** *File → Open Folder…* and pick the unzipped
   `wired-for-neuroscience` folder.
4. **Connect the board:** plug the board's **COM** port into your laptop, then
   run **MicroPico: Connect** from the Command Palette
   (`Ctrl+Shift+P` / `Cmd+Shift+P`). The first time, also run
   **MicroPico: Configure project**.
5. **Run a program:** open any `.py` file and click **Run** in the status bar
   (or **MicroPico: Run current file**). Stop it with **Ctrl+C** in the
   terminal or the MicroPico **Stop** button.

The boards come with MicroPython already installed — you don't need to flash anything.

## What's in here

| Folder | What it holds |
|--------|---------------|
| [`SETUP.md`](SETUP.md) | Laptop setup guide — VS Code, MicroPico, USB driver, first connection |
| [`schedule/`](schedule/) | The week's schedule (PDF) |
| [`starter/`](starter/) | Seven short starter programs, one idea each (blink, button, analog read, I²C scan, servo, WiFi, logger) |
| [`day1/`](day1/) | Day 1 — *Make, measure, and control a signal* |
| [`day2/`](day2/) | Day 2 — *Turn physical events into data* |
| [`day3/`](day3/) | Day 3 — *Digital devices, feedback, and communication* |
| [`laptop-tools/`](laptop-tools/) | Programs that run on **your laptop**, not the board: recording a log over USB and plotting it |

Each day folder has its own README listing which program goes with which session,
and a `figures/` folder with two drawings per program:

- `<program>-schematic.png` — the circuit: which pin connects to what, and why
- `<program>-wiring.png` — the same circuit as it looks on the breadboard

## How the programs are written

Every program is a single file that runs on its own — nothing imports anything
else, so breaking one file never breaks another.

Each file starts with a comment block that explains **what it does**, **how to
wire it**, and a section marked `PIN CONFIGURATION`. If your wiring is different,
change the numbers there and nothing else — no pin number appears anywhere
below that block.

Many session programs are **worked versions**. You'll usually be asked to build
your own from the previous block's code first. Comparing yours with the worked
version afterwards teaches more than starting from it.

## Pin map (same all week)

Every program, and every final project, uses the same pins. Once you've wired
something, it stays where it is. The one exception: on Day 1 the LDR and the
potentiometer swap places (LDR on GPIO9, pot on GPIO8), as on the Day 1 slides.
Rewire them at the start of Day 2.

| Part | GPIO | Note |
|------|------|------|
| LED | 5 | always through a 220–330 Ω resistor |
| Push-button | 4 | other leg to GND; uses the internal pull-up (pressed reads 0) |
| Piezo buzzer | 7 | through a 100 Ω resistor |
| LDR divider | 8 | first analog input (**Day 1 only: GPIO9**) |
| Potentiometer wiper | 9 | second analog input (**Day 1 only: GPIO8**) |
| FSR divider | 10 | third analog input |
| I²C SDA / SCL | 11 / 12 | MPU6050 |
| DHT11 data | 13 | |
| Beam-break receiver | 15 | |
| Second beam-break receiver | 16 | D2S6 two-beam state machine only |
| HC-SR04 TRIG / ECHO | 17 / 18 | ECHO **through a 1 kΩ / 2 kΩ divider** |
| Servo signal | 21 | servo powered from the separate 5 V supply |
| Onboard RGB LED | 48 | built in, no wiring |

### Rules that protect your board

- **Analog inputs must be GPIO1–GPIO10.** The other ADC is taken over by WiFi and
  returns garbage once the board connects.
- **Never power a servo from the ESP32's 3.3 V pin.** Use the separate 5 V supply,
  and join the two grounds.
- **The ESP32-S3's pins are 3.3 V only.** A 5 V signal (like the HC-SR04's ECHO)
  must go through a voltage divider first.
- **Don't use** GPIO19/20 (USB), GPIO35–37 (internal memory), or
  GPIO0/3/45/46 (boot pins).
- **Unplug USB before rewiring.**

## One log format, all week

From Day 2 on, every program that records data prints rows in the same
three-column CSV format:

```
timestamp_ms,sensor,value
1022,ldr,43210
1072,pot,32860
```

One format means one plotting script — see [`laptop-tools/`](laptop-tools/).

## Getting help

If something doesn't work for more than a couple of minutes, ask an instructor.
It's almost always a one-line fix: a cable in the wrong USB port, the wrong
serial port picked, a charge-only cable, or a wire one row off on the breadboard.
