# servo.py  -  ESP-2026 starter program 5 of 7
# =============================================================================
# WHAT IT DOES
#   Moves a hobby servo to a few named positions, then sweeps it smoothly back
#   and forth, then parks it in the middle and releases it.
#
# POWER - READ THIS BEFORE PLUGGING ANYTHING IN
#   A servo must NOT be powered from the ESP32's 3.3 V pin.  It pulls far more
#   current than the board can supply, and the usual result is that the ESP32
#   browns out and reboots the moment the servo moves.
#
#   Use the workshop's two-supply pattern:
#     top rails    = 3.3 V and GND from the ESP32   (sensors, LEDs, buttons)
#     bottom rails = 5 V and GND from the MB102 or a 4xAA pack   (servo only)
#     ONE wire joining the two GND (-) rails         <- this one is essential
#     the two + rails are NEVER joined               <- this one is destructive
#
#   The shared ground gives the servo's control signal something to be measured
#   against.  Without it the servo twitches or ignores you entirely.
#
# WIRING
#   Servo brown/black wire --- bottom GND rail (5 V supply)
#   Servo red wire         --- bottom + rail (5 V supply)
#   Servo orange/yellow    --- GPIO21 on the ESP32
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
SERVO_PIN = 21         # workshop convention: GPIO21, chosen because it sits on
                       # the lower header next to the 5 V rail
MIN_PULSE_US = 500     # pulse width the servo reads as 0 degrees
MAX_PULSE_US = 2500    # pulse width the servo reads as 180 degrees
# =============================================================================

from machine import Pin, PWM
import time

# A servo is told where to go by the WIDTH of a pulse repeated 50 times a
# second: about 0.5 ms means one end of its travel, about 2.5 ms the other.
# It is not told a speed and it does not report back - it just goes there.
servo = PWM(Pin(SERVO_PIN), freq=50)


def angle_to_duty(angle):
    """Convert 0-180 degrees into the 0-65535 number duty_u16() wants."""
    if angle < 0:
        angle = 0
    elif angle > 180:
        angle = 180
    pulse_us = MIN_PULSE_US + (MAX_PULSE_US - MIN_PULSE_US) * angle / 180
    # One full cycle at 50 Hz lasts 20000 us, and duty_u16 expresses the pulse
    # as a fraction of that cycle scaled to 65535.
    return int(pulse_us / 20000 * 65535)


def write_angle(angle):
    servo.duty_u16(angle_to_duty(angle))


print("Servo on GPIO{}.  Ctrl-C to stop.".format(SERVO_PIN))
print("If the ESP32 reboots when the servo moves, the servo is on the wrong")
print("supply - see the power note at the top of this file.")

try:
    # Step to three fixed positions, slowly enough to watch.
    for name, angle in (("0 (one end)", 0), ("90 (middle)", 90), ("180 (other end)", 180)):
        print("moving to {} degrees".format(name))
        write_angle(angle)
        time.sleep(1)           # servos need time to arrive; nothing tells you

    # Then sweep, one degree at a time, which is what "smooth" actually means:
    # a lot of small steps with a short wait between them.
    print("sweeping - Ctrl-C to stop")
    while True:
        for angle in range(0, 181, 2):
            write_angle(angle)
            time.sleep_ms(15)
        for angle in range(180, -1, -2):
            write_angle(angle)
            time.sleep_ms(15)

except KeyboardInterrupt:
    write_angle(90)
    time.sleep(0.5)
    servo.deinit()               # stop sending pulses; the servo goes limp
    print("stopped - parked at 90 degrees and released")
