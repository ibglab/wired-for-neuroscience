# Starter programs

Seven small MicroPython programs, one idea each, in the order the workshop
teaches them. They're the building blocks the session programs in `day1/`–`day3/`
grow out of — most session tasks start with "take `blink.py` and `button.py` and…".

To run one: open it in VS Code, connect with MicroPico, and click **Run** (or
**MicroPico: Run current file**). Stop with **Ctrl+C**.

| # | File | Idea it introduces | Used in | Figures |
|---|------|--------------------|---------|---------|
| 1 | [`blink.py`](blink.py) | An output pin, and a loop | D1S4 First circuit | [schematic](figures/1-blink-schematic.png) · [wiring](figures/1-blink-wiring.png) |
| 2 | [`button.py`](button.py) | An input pin, pull-ups, debouncing | D1S6 Push-button input | [schematic](figures/2-button-schematic.png) · [wiring](figures/2-button-wiring.png) |
| 3 | [`analog_read.py`](analog_read.py) | A continuous value, and the ADC's limits | D1S8 Analog sensing (`ANALOG_PIN = 9` for the LDR on Day 1) | [schematic](figures/3-analog_read-schematic.png) · [wiring](figures/3-analog_read-wiring.png) |
| 4 | [`i2c_scan.py`](i2c_scan.py) | A bus, an address, and how to isolate a fault | D3S3 I²C | [schematic](figures/4-i2c_scan-schematic.png) · [wiring](figures/4-i2c_scan-wiring.png) |
| 5 | [`servo.py`](servo.py) | Actuation, pulse widths, and separate supplies | D2S8 Motors & mechanics | [schematic](figures/5-servo-schematic.png) · [wiring](figures/5-servo-wiring.png) |
| 6 | [`wifi_webserver.py`](wifi_webserver.py) | The network as a fourth output channel | D3S7 WiFi | [schematic](figures/6-wifi_webserver-schematic.png) · [wiring](figures/6-wifi_webserver-wiring.png) |
| 7 | [`logger.py`](logger.py) | Saved data — the step that turns a reading into a measurement | Reference / projects | [schematic](figures/7-logger-schematic.png) · [wiring](figures/7-logger-wiring.png) |

## Notes

- **`servo.py`:** read the *POWER* section at the top of the file before plugging
  anything in. The servo runs from the separate 5 V supply, never from the board.
- **`wifi_webserver.py`:** fill in `SSID` and `PASSWORD` near the top with the
  workshop network details the instructors give you. Don't commit or share a
  copy with a real password in it.
- **`logger.py`:** the comment block at the top explains how to get the saved
  file back off the board.

## Using a different board

Every file starts with a `PIN CONFIGURATION` block. Change the numbers there and
nothing else. On a non-S3 ESP32, check which pins are on ADC1 before assuming
GPIO8 works as an analog input.
