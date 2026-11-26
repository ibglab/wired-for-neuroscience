# d2-09-hcsr04.py  -  Day 3, 09:10-10:00 (D3S2)  ·  Digital sensors: distance, every pair, after the DHT11
# =============================================================================
# WHAT IT DOES
#   Measures distance with an HC-SR04 ultrasonic module, logs it in the usual
#   CSV format, and builds a repeatability table against a FIXED target — a
#   book or a box at a measured distance that nobody touches.
#
# HOW IT WORKS
#   TRIG gets a 10 microsecond pulse. The module emits eight ultrasonic bursts
#   and then holds ECHO high for exactly as long as the sound takes to fly out
#   and back. Sound covers about 343 m/s, so a 1 cm round trip is about 58 us.
#   The module is a stopwatch; the distance is arithmetic you do afterwards.
#
# THE 5 V PROBLEM - READ BEFORE WIRING
#   An HC-SR04 runs from 5 V and its ECHO pin outputs 5 V. The ESP32-S3's pins
#   are 3.3 V and are NOT 5 V tolerant. ECHO must go through a divider:
#
#       ECHO --- 1 kohm ---+--- GPIO18
#                          |
#                        2 kohm
#                          |
#                         GND
#
#   That turns 5 V into 3.3 V. TRIG is an input to the module and can be
#   driven from 3.3 V directly.
#
# WIRING
#   VCC --- 5 V from the external supply (MB102). Only use the board's 5V pin
#           if a meter shows it really gives ~5 V on USB power - on the
#           workshop's dual-USB-C boards it often doesn't.
#   GND --- GND, joined to the ESP32's ground
#   TRIG --- GPIO17
#   ECHO --- divider --- GPIO18
#
# PIN CONFIGURATION
TRIG_PIN = 17
ECHO_PIN = 18
PERIOD_MS = 100
TABLE_SAMPLES = 20
TIMEOUT_US = 30000       # about 5 m; beyond this there is no echo to wait for
# =============================================================================

from machine import Pin, time_pulse_us
import time

trig = Pin(TRIG_PIN, Pin.OUT, value=0)
echo = Pin(ECHO_PIN, Pin.IN)


def measure_cm():
    """One ping. Returns centimetres, or None if nothing came back."""
    trig.value(0)
    time.sleep_us(5)
    trig.value(1)
    time.sleep_us(10)        # the module wants a 10 us trigger pulse
    trig.value(0)

    try:
        us = time_pulse_us(echo, 1, TIMEOUT_US)
    except OSError:
        return None
    if us < 0:
        return None

    # 343 m/s = 0.0343 cm/us, and the pulse covers the distance twice.
    return us * 0.0343 / 2


print("HC-SR04: TRIG GPIO{}, ECHO GPIO{} (through a divider!)"
      .format(TRIG_PIN, ECHO_PIN))
print("Aim it at a fixed target at a measured distance and do not move either.")
print("")
print("timestamp_ms,sensor,value")

start = time.ticks_ms()
readings = []
misses = 0

try:
    while True:
        cm = measure_cm()
        ms = time.ticks_diff(time.ticks_ms(), start)

        if cm is None:
            misses += 1
            print("{},distance_cm,   # no echo".format(ms))
        else:
            print("{},distance_cm,{:.1f}".format(ms, cm))
            if len(readings) < TABLE_SAMPLES:
                readings.append(cm)
                if len(readings) == TABLE_SAMPLES:
                    lo, hi = min(readings), max(readings)
                    mean = sum(readings) / len(readings)
                    print("")
                    print("--- repeatability, {} pings at one fixed target ---"
                          .format(TABLE_SAMPLES))
                    print("mean {:.1f} cm   range {:.1f} to {:.1f} cm   spread {:.1f} cm"
                          .format(mean, lo, hi, hi - lo))
                    print("{} pings returned nothing at all".format(misses))
                    print("")
                    print("Measure the real distance with a ruler and compare.")
                    print("The difference between mean and ruler is ACCURACY;")
                    print("the spread is PRECISION. They are not the same thing,")
                    print("and a sensor can easily have one without the other.")
                    print("")

        time.sleep_ms(PERIOD_MS)

except KeyboardInterrupt:
    print("stopped")

# -----------------------------------------------------------------------------
# WHAT MAKES THIS SENSOR LIE
#   - A soft or angled target scatters the sound and returns nothing.
#   - Below about 2 cm the echo arrives before the module is listening.
#   - The speed of sound changes with temperature - about 0.6 m/s per degree,
#     which is a real error over a few metres if the room is warm.
# -----------------------------------------------------------------------------
