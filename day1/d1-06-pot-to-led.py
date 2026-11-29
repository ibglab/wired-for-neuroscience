# d1-06-pot-to-led.py  -  Day 1, 14:30-15:30 (D1S8)  ·  Analog sensing: the knob sets the blink rate
# =============================================================================
# WHAT IT DOES
#   Turns the knob into something you can see: the potentiometer sets how fast
#   the LED blinks. Turn it one way and the LED crawls, the other way and it
#   flickers. It also prints the raw reading and the blink period, so the
#   number on screen and the behaviour in front of you move together.
#
#   This is the first program where an input controls an output. Nothing here
#   is new — it is analog_read.py and blink.py joined by one line of arithmetic.
#
# WIRING - a potentiometer is a divider you can turn
#   One outer leg --- 3.3 V
#   Other outer leg --- GND
#   Middle leg (wiper) --- GPIO8
#   (Day 1 wiring, as on the D1S8 slides: pot on GPIO8, LDR divider on GPIO9.
#    From Day 2 on the two swap: LDR on GPIO8, pot on GPIO9.)
#
#   Reverse the two outer legs and the knob works backwards. Nothing breaks.
#
# PIN CONFIGURATION
POT_PIN = 8            # must be GPIO1-GPIO10 (ADC1); Day 1: pot on GPIO8
LED_PIN = 5
MIN_PERIOD_MS = 40     # fastest blink, knob at one end
MAX_PERIOD_MS = 1200   # slowest blink, knob at the other end
# =============================================================================

from machine import Pin, ADC
import time

pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)
led = Pin(LED_PIN, Pin.OUT)


def scale(raw, out_low, out_high):
    """Map a 0-65535 reading onto a useful range of numbers."""
    return out_low + (out_high - out_low) * raw / 65535


print("Turn the knob. Ctrl-C to stop.")
print("raw      period_ms")

last_print = time.ticks_ms()

try:
    while True:
        raw = pot.read_u16()
        period = int(scale(raw, MIN_PERIOD_MS, MAX_PERIOD_MS))

        # The knob is read once per half-cycle, so a turn takes effect on the
        # next blink rather than instantly. That lag is worth noticing: the
        # program can only respond as often as its loop comes round.
        led.value(1)
        time.sleep_ms(period)
        led.value(0)
        time.sleep_ms(period)

        if time.ticks_diff(time.ticks_ms(), last_print) > 500:
            print("{:<8} {}".format(raw, period))
            last_print = time.ticks_ms()

except KeyboardInterrupt:
    led.value(0)
    print("stopped")
