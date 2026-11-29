# d1-03-rgb-traffic-light.py  -  Day 1, 11:15-11:45 (D1S4)  ·  Tweak challenge, one answer
# =============================================================================
# WHAT IT DOES
#   Instructor's reference for the "play with it" challenge: the onboard RGB
#   LED steps through red -> green -> blue, with its own time for each colour.
#   Pairs should get here by editing d1-03-rgb-blink.py, not from this file.
#
# PIN CONFIGURATION
RGB_PIN = 48
BRIGHTNESS = 40        # 0-255, applied to whichever colour is on
STEPS = [              # (name, (red, green, blue), seconds)
    ("red",   (1, 0, 0), 1.0),
    ("green", (0, 1, 0), 1.0),
    ("blue",  (0, 0, 1), 0.5),
]
# =============================================================================

from machine import Pin
import neopixel
import time

pixel = neopixel.NeoPixel(Pin(RGB_PIN), 1)

try:
    while True:
        for name, (r, g, b), seconds in STEPS:
            pixel[0] = (r * BRIGHTNESS, g * BRIGHTNESS, b * BRIGHTNESS)
            pixel.write()
            print(name)
            time.sleep(seconds)

except KeyboardInterrupt:
    pixel[0] = (0, 0, 0)
    pixel.write()
    print("stopped - LED off")
