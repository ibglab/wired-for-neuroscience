# button.py  -  ESP-2026 starter program 2 of 7
# =============================================================================
# WHAT IT DOES
#   Watches a pushbutton and prints a line every time it is pressed, with the
#   press number and how long it had been since the previous press.
#   The LED mirrors the button so you can see the input without reading text.
#
# WIRING
#   One leg of the button --- GPIO4
#   Other leg of the button --- GND
#   No resistor needed: we switch on the ESP32's own internal pull-up.
#
#   With a pull-up, the pin sits at 3.3 V (reads 1) when the button is open,
#   and the button pulls it down to 0 V (reads 0) when pressed.  So PRESSED
#   READS 0.  This surprises everyone once; after that it is obvious.
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
BUTTON_PIN = 4         # workshop convention: GPIO4 is always the first button
LED_PIN = 5            # workshop convention: GPIO5 is always the LED
DEBOUNCE_MS = 30       # ignore further changes for this long after one edge
# =============================================================================

from machine import Pin
import time

button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
led = Pin(LED_PIN, Pin.OUT)

presses = 0
last_state = button.value()        # 1 = not pressed, 0 = pressed
last_change_ms = time.ticks_ms()
last_press_ms = None

print("Press the button on GPIO{}.  Ctrl-C to stop.".format(BUTTON_PIN))

try:
    while True:
        state = button.value()
        now = time.ticks_ms()

        # A mechanical switch does not close cleanly: for a few milliseconds
        # it bounces open/closed, which the ESP32 is fast enough to see as
        # several presses.  Ignoring changes that arrive too soon after the
        # last one ("debouncing") is what makes the count trustworthy.
        if state != last_state and time.ticks_diff(now, last_change_ms) > DEBOUNCE_MS:
            last_change_ms = now
            last_state = state

            if state == 0:                       # 1 -> 0 is the press edge
                presses += 1
                led.value(1)

                if last_press_ms is None:
                    print("press {}".format(presses))
                else:
                    gap = time.ticks_diff(now, last_press_ms)
                    print("press {}  ({} ms since the last one)".format(presses, gap))
                last_press_ms = now
            else:                                # 0 -> 1 is the release edge
                led.value(0)

        # A short sleep keeps this loop from running flat out for no reason.
        # It also sets the finest gap this program can resolve - worth
        # remembering when you start measuring reaction times.
        time.sleep_ms(1)

except KeyboardInterrupt:
    led.value(0)
    print("stopped - {} presses counted".format(presses))
