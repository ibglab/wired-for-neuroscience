# d1-04-debug-lab.py  -  Day 1, 11:45-12:15 (D1S5)  ·  Modifying and debugging mini-lab
# =============================================================================
# WHAT THIS SESSION IS FOR
#   Two deliberately broken LED circuits, diagnosed with a multimeter rather
#   than by staring at code. This program is the known-good half: it holds the
#   pin steadily HIGH or LOW on command, so the meter reads a stable voltage
#   instead of chasing a blink.
#
# HOW TO USE IT
#   Run the file. It holds GPIO5 HIGH for 10 seconds, then LOW for 10 seconds,
#   announcing each change, and repeats. Measure during the HIGH phase.
#
#   Expected readings on a working circuit, meter in DC volts:
#     GPIO5 pin to GND ................ about 3.3 V
#     across the resistor ............. about 1.3 V
#     across the LED .................. about 2.0 V
#     the three add up to the supply — that is the whole point
#
# THE TWO FAULTS TO DIAGNOSE
#   Fault A: the LED is reversed.
#            LED reads about 3.3 V across it, resistor reads about 0 V,
#            no current flows anywhere. Nothing is damaged.
#   Fault B: one leg is in the wrong column (a break in the chain).
#            The pin still reads 3.3 V, but there is 0 V across both parts
#            and no path back to GND. Follow the voltage until it disappears.
#
# WIRING
#   The blink circuit from this morning, unchanged:
#   GPIO5 ---[ 220-330 ohm ]--- LED anode ... LED cathode --- GND
#
# PIN CONFIGURATION
LED_PIN = 5
PHASE_SECONDS = 10
# =============================================================================

from machine import Pin
import time

led = Pin(LED_PIN, Pin.OUT)

print("Debug lab - GPIO{} is driven HIGH and LOW in {} second phases."
      .format(LED_PIN, PHASE_SECONDS))
print("Measure with the meter while it is HIGH.  Ctrl-C to stop.")
print("")

try:
    while True:
        led.value(1)
        print("HIGH  - measure now: pin-to-GND, across R1, across LED1")
        time.sleep(PHASE_SECONDS)

        led.value(0)
        print("LOW   - everything should now read close to 0 V")
        time.sleep(PHASE_SECONDS)

except KeyboardInterrupt:
    led.value(0)
    print("stopped - pin driven LOW")
