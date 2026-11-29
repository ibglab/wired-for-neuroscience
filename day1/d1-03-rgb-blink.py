# d1-03-rgb-blink.py  -  Day 1, 11:15-11:45 (D1S4)  ·  First circuit, part 1 (onboard LED)
# =============================================================================
# WHAT IT DOES
#   Blinks the board's own RGB LED once per second, forever. No wiring needed.
#   Stop it with Ctrl-C in the REPL, or the MicroPico stop button.
#
# WHY THIS LED NEEDS A LIBRARY
#   The onboard LED is a WS2812 "NeoPixel": a red, a green and a blue LED plus
#   a tiny controller chip, all in one 5 mm package. GPIO48 does not power it.
#   GPIO48 sends it a short burst of pulses that encode a colour, and the chip
#   lights its own LEDs. The neopixel module produces those pulses for us.
#
#   Part 2 of this session swaps it for a plain LED on the breadboard, where
#   the pin itself is the power: on = 3.3 V, off = 0 V. That version is
#   blink.py in the starter folder (LED on GPIO5) -
#   compare the two files line by line.
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
RGB_PIN = 48           # Hosyond ESP32-S3 N16R8: onboard WS2812 is on GPIO48
COLOR = (0, 0, 40)     # (red, green, blue), each 0-255. 255 is blinding - stay low
ON_SECONDS = 0.5       # how long the LED stays lit
OFF_SECONDS = 0.5      # how long it stays dark
# =============================================================================

from machine import Pin
import neopixel
import time

# One NeoPixel on RGB_PIN. Setting pixel[0] only changes a value in memory;
# nothing happens on the LED until write() sends it down the wire.
pixel = neopixel.NeoPixel(Pin(RGB_PIN), 1)

print("Blinking the onboard RGB LED on GPIO{}.  Ctrl-C to stop.".format(RGB_PIN))

try:
    while True:
        pixel[0] = COLOR          # choose the colour...
        pixel.write()             # ...and send it to the LED's chip
        print("on")
        time.sleep(ON_SECONDS)

        pixel[0] = (0, 0, 0)      # (0, 0, 0) = all three colours off
        pixel.write()
        print("off")
        time.sleep(OFF_SECONDS)

except KeyboardInterrupt:
    # Leave the hardware in a known state when the program stops.
    pixel[0] = (0, 0, 0)
    pixel.write()
    print("stopped - LED off")
