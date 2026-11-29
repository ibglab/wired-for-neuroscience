# d2-05-beam-break.py  -  Day 2, 11:45-12:30 (D2S5)  ·  Beam-break sensor
# =============================================================================
# WHAT IT DOES
#   Reads an infrared break-beam pair — the first DIGITAL event sensor of the
#   week — prints every state change, counts breaks, and logs them in the same
#   timestamp_ms,sensor,value format as everything else today.
#
#   In a behavioural rig this same part counts a nose-poke, a gate crossing,
#   a lever entry, or a mouse passing a point in a corridor. The electronics
#   do not care which; the experiment does.
#
# WHAT IS DIFFERENT FROM THIS MORNING
#   The analog sensors needed a threshold you chose. This one has already
#   decided: its output is HIGH when the beam is intact and LOW when broken.
#   What you get instead is a new problem — the edge is not always clean, so
#   a slow hand can produce several transitions. That is bounce, and it is the
#   digital cousin of the noise you handled with hysteresis this morning.
#
# WIRING
#   Receiver (3-wire):  3.3 V --- red     GND --- black     OUT (white) --- GPIO15
#   Emitter  (2-wire):  3.3 V --- red     GND --- black
#   Power both from 3.3 V so OUT can never go above 3.3 V. Never 5 V into a GPIO.
#
#   The receiver needs a pull-up. Most modules have one; if the reading never
#   changes, set BEAM_PULLUP = True below to use the ESP32's internal one.
#
# PIN CONFIGURATION
BEAM_PIN = 15
LED_PIN = 5
BEAM_PULLUP = True
BROKEN_VALUE = 0       # what the pin reads while the beam is blocked
DEBOUNCE_MS = 20
# =============================================================================

from machine import Pin
import time

beam = Pin(BEAM_PIN, Pin.IN, Pin.PULL_UP if BEAM_PULLUP else None)
led = Pin(LED_PIN, Pin.OUT)

state = beam.value()
last_change = time.ticks_ms()
start = last_change
breaks = 0
break_started = None

print("Beam-break on GPIO{}. Wave a hand through the beam. Ctrl-C to stop."
      .format(BEAM_PIN))
print("timestamp_ms,sensor,value")

try:
    while True:
        now = time.ticks_ms()
        reading = beam.value()

        if reading != state and time.ticks_diff(now, last_change) > DEBOUNCE_MS:
            state = reading
            last_change = now
            t = time.ticks_diff(now, start)

            if state == BROKEN_VALUE:
                breaks += 1
                break_started = t
                led.value(1)
                print("{},beam,0   # broken - break {}".format(t, breaks))
            else:
                led.value(0)
                if break_started is not None:
                    print("{},beam,1   # intact after {} ms"
                          .format(t, t - break_started))
                else:
                    print("{},beam,1   # intact".format(t))

        time.sleep_ms(1)

except KeyboardInterrupt:
    led.value(0)
    print("")
    print("stopped - {} breaks counted".format(breaks))
    print("Now count by hand while a partner waves: do the two numbers agree?")
    print("If not, you have just found your instrument's error rate.")
