# servo-pot.py  -  Day 2, 15:30-16:45 (D2S8)  ·  Motors & mechanics: knob to angle
# =============================================================================
# WHAT IT DOES
#   The potentiometer sets the servo's angle. Turn the knob end to end and the
#   servo arm follows from 0 to 180 degrees.
#
#   Two scalings, one after the other:
#     knob   0-65535       ->  angle 0-180 degrees
#     angle  0-180 degrees ->  a 0.5-2.5 ms pulse in every 20 ms cycle
#
# POWER - READ THIS BEFORE PLUGGING ANYTHING IN (same rules as servo.py)
#   top rails    = 3.3 V and GND from the ESP32   (the pot)
#   bottom rails = 5 V and GND from the MB102 or a 4xAA pack   (servo only)
#   ONE wire joining the two GND (-) rails         <- essential
#   the two + rails are NEVER joined               <- destructive
#   Symptom of getting it wrong: the ESP32 reboots the moment the servo moves.
#   Ask an instructor to check before the first power-up.
#
# WIRING
#   Potentiometer: outer legs to the 3.3 V + and - rails, wiper to GPIO9
#   Servo brown/black --- bottom GND rail (5 V supply)
#   Servo red         --- bottom + rail (5 V supply)
#   Servo orange      --- GPIO21
#
# PIN CONFIGURATION
POT_PIN = 9            # Day 2 convention: pot on GPIO9
SERVO_PIN = 21
MIN_PULSE_US = 500     # pulse the servo reads as 0 degrees
MAX_PULSE_US = 2500    # pulse the servo reads as 180 degrees
# =============================================================================

from machine import Pin, ADC, PWM
import time

pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)
servo = PWM(Pin(SERVO_PIN), freq=50)     # one pulse every 20 ms


def angle_to_duty(angle):
    """0-180 degrees -> the 0-65535 number duty_u16() wants."""
    pulse_us = MIN_PULSE_US + (MAX_PULSE_US - MIN_PULSE_US) * angle / 180
    return int(pulse_us / 20000 * 65535)    # 20000 us = one 50 Hz cycle


print("Turn the knob on GPIO{}; the servo on GPIO{} follows.  Ctrl-C to stop."
      .format(POT_PIN, SERVO_PIN))
print("raw      angle")

last_print = time.ticks_ms()

try:
    while True:
        raw = pot.read_u16()
        angle = raw * 180 / 65535
        servo.duty_u16(angle_to_duty(angle))

        if time.ticks_diff(time.ticks_ms(), last_print) > 300:
            print("{:<8} {:.0f}".format(raw, angle))
            last_print = time.ticks_ms()

        time.sleep_ms(20)       # one servo cycle

except KeyboardInterrupt:
    servo.deinit()              # stop the pulses; the servo goes limp
    print("stopped - servo released")

# -----------------------------------------------------------------------------
# THINGS TO TRY
#   - The servo jitters with the knob still. That is ADC noise turned into
#     movement. Average a few readings, or only move when the angle changes by
#     more than a degree or two.
#   - Limit the range to 45-135 degrees: the knob still turns end to end.
#   - servo.py: fixed positions and sweeps, without the knob.
# -----------------------------------------------------------------------------
