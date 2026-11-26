# Day 2 — Turn physical events into data

Logging a sensor, turning a continuous signal into discrete events, and timing
them honestly.

Programs marked *(starter)* are in [`../starter/`](../starter/). Drawings are in
[`figures/`](figures/). Laptop-side tools are in [`../laptop-tools/`](../laptop-tools/).

| Session | Program | What it does | Figures |
|---------|---------|--------------|---------|
| D2S2 Analog sensing & live logging | [`d2-02-csv-logging.py`](d2-02-csv-logging.py) | Samples the LDR (GPIO8) and pot (GPIO9) every 50 ms, prints CSV rows and saves them to `d2_log.csv` on the board | [schematic](figures/d2-02-csv-logging-schematic.png) · [wiring](figures/d2-02-csv-logging-wiring.png) |
| | [`../laptop-tools/d2-02-capture-laptop.py`](../laptop-tools/d2-02-capture-laptop.py) | *Runs on the laptop.* Records the board's rows straight into a CSV file on your laptop | — |
| | [`../laptop-tools/plot_log.py`](../laptop-tools/plot_log.py) | *Runs on the laptop.* Plots any workshop log and prints a summary | — |
| D2S3 Event detection | [`d2-03-threshold-events.py`](d2-03-threshold-events.py) | Measures your sensor's baseline and noise, derives two thresholds (hysteresis), logs each event's start, end and duration | [schematic](figures/d2-03-threshold-events-schematic.png) · [wiring](figures/d2-03-threshold-events-wiring.png) |
| D2S4 Timing lab | [`d2-04-reaction-time-analog.py`](d2-04-reaction-time-analog.py) | Yesterday's reaction-time task, with the button replaced by the analog event detector | [schematic](figures/d2-04-reaction-time-analog-schematic.png) · [wiring](figures/d2-04-reaction-time-analog-wiring.png) |
| D2S5 Beam-break sensor | [`d2-05-beam-break.py`](d2-05-beam-break.py) | Reads an IR break-beam on GPIO15, counts and logs breaks | [schematic](figures/d2-05-beam-break-schematic.png) · [wiring](figures/d2-05-beam-break-wiring.png) |
| D2S6 Event-detector state machine | [`d2-06-state-machine.py`](d2-06-state-machine.py) | ARMED → TRIGGERED → REFRACTORY: one crossing counted once | [schematic](figures/d2-06-state-machine-schematic.png) · [wiring](figures/d2-06-state-machine-wiring.png) |
| D2S7 Interrupts vs polling | [`d2-07-interrupts.py`](d2-07-interrupts.py) | Counts the same input by polling and by interrupt, side by side, then slows the loop down to show what polling misses | [schematic](figures/d2-07-interrupts-schematic.png) · [wiring](figures/d2-07-interrupts-wiring.png) |
| D2S8 Motors & mechanics | [`d3-04-piezo-tones.py`](d3-04-piezo-tones.py) | Piezo tones and behavioural cues (go, error, alert, sweep), then measures your piezo's resonant frequency | [schematic](figures/d3-04-piezo-tones-schematic.png) · [wiring](figures/d3-04-piezo-tones-wiring.png) |
| | `servo.py` *(starter)* | Servo positions and sweeps — **5 V supply, joined grounds** | [schematic](../starter/figures/5-servo-schematic.png) · [wiring](../starter/figures/5-servo-wiring.png) |

File names keep the numbering of the instructor's master copy, so a few
(like `d3-04-piezo-tones.py`) carry a different day number than the folder
they're in. The table above shows when each one is used.

## Recording and plotting a log

There are two ways to get the D2S2 data onto your laptop:

1. **From the board's file.** `d2-02-csv-logging.py` appends every row to
   `d2_log.csv` on the board. Download it with MicroPico's file browser.
2. **Live over USB.** Upload `d2-02-csv-logging.py` to the board, disconnect
   MicroPico, and run `d2-02-capture-laptop.py` on the laptop. See
   [`../laptop-tools/README.md`](../laptop-tools/README.md).

Then plot either file with `plot_log.py`.

## Write these down

- **Baselines.** Hold the sensor in a known state for ten seconds and record a
  label and a value (`dark 61000`, `room light 34000`). Every threshold later
  in the week is derived from numbers like these, never guessed.
- **Your sampling period**, next to every timing result you report. A number
  printed to the millisecond is not accurate to the millisecond.

## Concepts you'll meet today

- A fixed log format: `timestamp_ms,sensor,value`
- Baseline, noise, and thresholds derived from them
- Hysteresis (two thresholds) and debouncing — the analog and digital versions
  of the same problem
- State machines and refractory periods
- Polling vs interrupts
- PWM used three ways: LED brightness (duty cycle), servo position (pulse
  width), piezo pitch (frequency)
