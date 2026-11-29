# d1-05-analog-read.py  -  Day 1, 14:30-15:30 (D1S8)  ·  Analog sensing: read and print
# =============================================================================
# WHAT IT DOES
#   Reads one analog pin a few times a second and prints the raw number and
#   the voltage it stands for. Nothing else: no LED, no thresholds, no file.
#   It is the first thing to run after wiring a divider - turn the knob, cover
#   the LDR, and watch the number follow.
#
# FROM VOLTS TO A NUMBER
#   The ADC (analog-to-digital converter) inside the ESP32 turns the voltage
#   on the pin into a number:
#       0 V      ->      0
#       1.65 V   ->  ~32800
#       3.3 V    ->  ~65535
#   read_u16() always gives 0-65535 (12 bits inside, scaled up), on every
#   board. It is a proxy, not a voltmeter: noisy, and least accurate near
#   0 V and 3.3 V.
#
# WIRING - Day 1, as on the D1S8 slides
#   LDR divider:    3.3 V --- LDR --- GPIO9 --- 10 kohm --- GND
#   Potentiometer:  outer legs to 3.3 V and GND, wiper (middle leg) to GPIO8
#
#   ANALOG_PIN = 9 reads the LDR, ANALOG_PIN = 8 reads the knob.
#   The pot's middle leg goes to a GPIO, never to a rail: turned to the end,
#   that is a short circuit.
#
# IMPORTANT - ONLY SOME PINS CAN DO THIS
#   Analog only on GPIO1-GPIO10 (ADC1). The other ADC belongs to WiFi.
#
# PIN CONFIGURATION
ANALOG_PIN = 9         # Day 1: LDR on GPIO9, pot on GPIO8
PERIOD_MS = 200        # five readings a second
# =============================================================================

from machine import Pin, ADC
import time

adc = ADC(Pin(ANALOG_PIN))
adc.atten(ADC.ATTN_11DB)   # 0-3.3 V. Forget this and everything above ~1 V
                           # reads maximum.

print("Reading GPIO{}.  Ctrl-C to stop.".format(ANALOG_PIN))
print("raw      volts")

try:
    while True:
        raw = adc.read_u16()          # 0 ... 65535
        volts = raw * 3.3 / 65535
        print("{:<8} {:.2f}".format(raw, volts))
        time.sleep_ms(PERIOD_MS)

except KeyboardInterrupt:
    print("stopped")

# -----------------------------------------------------------------------------
# THINGS TO TRY
#   - Cover the LDR. Does the number go up or down? Why that direction?
#   - Hands off for 10 s. How much do the last digits wander? That is noise.
#   - Meter on DC volts, GPIO9 row to the - rail. Same volts as printed?
#   - For the baseline table (lit / dark, min and max) use analog_read.py in
#     the starter folder with ANALOG_PIN = 9: it keeps the min and max for you.
# -----------------------------------------------------------------------------
