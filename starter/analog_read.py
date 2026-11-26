# analog_read.py  -  ESP-2026 starter program 3 of 7
# =============================================================================
# WHAT IT DOES
#   Reads a varying voltage on an analog pin five times a second and prints the
#   raw number, the voltage it corresponds to, and the smallest and largest
#   values seen so far.  Use it with an LDR, an FSR, or a potentiometer.
#
# WIRING - a voltage divider.  The sensor and a fixed resistor share 3.3 V
#   between them, and the ESP32 measures the point where they meet:
#
#   3.3 V ---[ sensor (LDR / FSR / pot) ]---+---[ 10k ohm ]--- GND
#                                           |
#                                        GPIO8   <- the "node" the drawings name
#
# IMPORTANT - ONLY SOME PINS CAN DO THIS
#   On the ESP32-S3 only GPIO1..GPIO10 (ADC1) can be read while WiFi is on.
#   The other analog pins belong to ADC2, which WiFi takes over.  Every project
#   in this workshop uses GPIO8 and GPIO9 for exactly this reason.
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
ANALOG_PIN = 8         # workshop convention: GPIO8 is the first analog input
SAMPLES_PER_SECOND = 5
# =============================================================================

from machine import Pin, ADC
import time

adc = ADC(Pin(ANALOG_PIN))

# Attenuation sets the voltage range the ADC can see.  ATTN_11DB is the widest
# setting and covers roughly 0 - 3.3 V, which is what a 3.3 V divider needs.
# Without it the pin saturates at about 1 V and everything reads "maximum".
adc.atten(ADC.ATTN_11DB)

# read_u16() always returns 0..65535 whatever the chip's real resolution is,
# so the same code works on every board.  It is a proxy, not a calibrated
# voltmeter: the ESP32 ADC is noisy and not perfectly linear near the ends.
lowest = 65535
highest = 0
period_ms = int(1000 / SAMPLES_PER_SECOND)

print("Reading GPIO{}.  Cover/press/turn the sensor.  Ctrl-C to stop.".format(ANALOG_PIN))
print("raw      volts   min      max")

try:
    while True:
        raw = adc.read_u16()
        volts = raw * 3.3 / 65535

        if raw < lowest:
            lowest = raw
        if raw > highest:
            highest = raw

        print("{:<8} {:<7.2f} {:<8} {:<8}".format(raw, volts, lowest, highest))
        time.sleep_ms(period_ms)

except KeyboardInterrupt:
    print("stopped - range seen: {} to {} (of 0 to 65535)".format(lowest, highest))
    print("That range is your usable signal. If it is narrow, change the fixed")
    print("resistor until the sensor's working range fills more of the scale.")
