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
| D1S8 Analog sensing | [`d1-05-analog-read.py`](d1-05-analog-read.py) | Reads one analog pin and prints the raw value and volts — no LED. LDR on GPIO9 (set `ANALOG_PIN = 8` for the pot) | [schematic](figures/d1-05-analog-read-schematic.png) · [wiring](figures/d1-05-analog-read-wiring.png) |
| | `analog_read.py` *(starter)* | The baseline table: same reading, plus the min and max seen. Set `ANALOG_PIN = 9` for the LDR | [schematic](../starter/figures/3-analog_read-schematic.png) · [wiring](../starter/figures/3-analog_read-wiring.png) |
| | [`d1-06-pot-to-led.py`](d1-06-pot-to-led.py) | The potentiometer (GPIO8) sets how fast the LED blinks | [schematic](figures/d1-06-pot-to-led-schematic.png) · [wiring](figures/d1-06-pot-to-led-wiring.png) |
| D1S10 Challenge: reaction time | [`d1-07-reaction-time.py`](d1-07-reaction-time.py) | Random 1–3 s wait, LED cue, time to button press, 10 trials | [schematic](figures/d1-07-reaction-time-schematic.png) · [wiring](figures/d1-07-reaction-time-wiring.png) |

> **Day 1 analog pins:** potentiometer wiper on **GPIO8**, LDR divider on
> **GPIO9**, as on the D1S8 slides. On Day 2 the two swap (LDR on GPIO8, pot on
> GPIO9) and stay that way for the rest of the week.
>
> **PWM** (`d1-08-pwm-brightness.py`) moved to Day 2, 15:00 — see
> [`../day2/README.md`](../day2/README.md).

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
- `time.ticks_ms()` and `time.ticks_diff()` for timing
