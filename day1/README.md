# Day 1 — Make, measure, and control a signal

From a blinking LED to a working reaction-time instrument.

Programs marked *(starter)* are in [`../starter/`](../starter/). Drawings are in
[`figures/`](figures/).

| Session | Program | What it does | Figures |
|---------|---------|--------------|---------|
| D1S2 Setup & verification | — | Follow [`../SETUP.md`](../SETUP.md) and get `>>>` in the REPL | — |
| D1S4 First circuit | [`d1-03-rgb-blink.py`](d1-03-rgb-blink.py) | Blinks the board's built-in RGB LED — no wiring | — |
| | [`d1-03-rgb-traffic-light.py`](d1-03-rgb-traffic-light.py) | One answer to the "tweak it" challenge: red → green → blue. Try it yourself first | — |
| | `blink.py` *(starter)* | The same blink, now on a breadboard LED on GPIO5 | [schematic](../starter/figures/1-blink-schematic.png) · [wiring](../starter/figures/1-blink-wiring.png) |
| D1S5 Modifying & debugging | [`d1-04-debug-lab.py`](d1-04-debug-lab.py) | Holds GPIO5 HIGH/LOW for 10 s at a time so you can measure the circuit with a multimeter | [schematic](figures/d1-04-debug-lab-schematic.png) · [wiring](figures/d1-04-debug-lab-wiring.png) |
| D1S6 Push-button input | `button.py` *(starter)* | Button on GPIO4 controls the LED | [schematic](../starter/figures/2-button-schematic.png) · [wiring](../starter/figures/2-button-wiring.png) |
| D1S8 Analog sensing | `analog_read.py` *(starter)* | Reads a voltage divider (LDR or pot) and prints the value | [schematic](../starter/figures/3-analog_read-schematic.png) · [wiring](../starter/figures/3-analog_read-wiring.png) |
| | [`d1-06-pot-to-led.py`](d1-06-pot-to-led.py) | The potentiometer sets how fast the LED blinks | [schematic](figures/d1-06-pot-to-led-schematic.png) · [wiring](figures/d1-06-pot-to-led-wiring.png) ⚠ |
| D1S9 PWM *(optional)* | [`d1-08-pwm-brightness.py`](d1-08-pwm-brightness.py) | Fades the LED, then lets the knob set its brightness | [schematic](figures/d1-08-pwm-brightness-schematic.png) · [wiring](figures/d1-08-pwm-brightness-wiring.png) ⚠ |
| D1S10 Challenge: reaction time | [`d1-07-reaction-time.py`](d1-07-reaction-time.py) | Random 1–3 s wait, LED cue, time to button press, 10 trials | [schematic](figures/d1-07-reaction-time-schematic.png) · [wiring](figures/d1-07-reaction-time-wiring.png) |

> **⚠ Potentiometer pin:** the drawings for `d1-06` and `d1-08` show the
> potentiometer wiper on **GPIO8**, but the programs use **GPIO9** (GPIO8 is
> now reserved for the LDR). Either wire the wiper to GPIO9, or wire it as
> drawn and change `POT_PIN = 9` to `POT_PIN = 8` at the top of the file.

## The reaction-time challenge

The specification:

> Press START. Wait a random 1–3 seconds. Turn on the LED. Measure how quickly
> the participant presses the button. Repeat 10 times.

Build your own version by combining `blink.py` and `button.py` **before**
opening `d1-07-reaction-time.py`. Then compare. Typical human simple visual
reaction times are 180–280 ms; anything under ~100 ms is an anticipation, not a
response.

## Concepts you'll meet today

- 3.3 V logic, ground, polarity, and why an LED always needs a series resistor
- Inputs vs outputs; the internal pull-up and why an unconnected input "floats"
- Voltage dividers and the analog-to-digital converter (readings run 0–65535)
- PWM: faking "half on" by switching on and off very fast
- `time.ticks_ms()` and `time.ticks_diff()` for timing
