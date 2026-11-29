# d1-08-pwm-brightness.py  -  Day 2, 15:00-15:30 (D1S9, moved from Day 1)  ·  PWM
# =============================================================================
# THE IDEA
#   A GPIO pin has two states, on and off. It cannot output half a volt. So how
#   do you get half brightness?
#
#   You switch it on and off faster than the eye can follow, and vary the
#   FRACTION of each cycle that it spends on. 10% on looks dim, 90% on looks
#   bright, and nothing in between is ever actually output. That fraction is
#   called the duty cycle, and the technique is pulse-width modulation.
#
#   It is the same mechanism as servo.py, used for a different purpose: there
#   the servo reads the pulse WIDTH as a position; here the eye averages the
#   pulses into an apparent brightness.
#
# WHAT THIS PROGRAM DOES
#   Part 1: fades the LED up and down a few times, printing the duty cycle.
#   Part 2: hands control to the potentiometer, so the knob sets brightness
#           directly — the same knob that set the blink RATE on Day 1.
#           Set CURVE = True to try the squared version from the slides.
#
# WIRING - the Day 2 board, nothing to rewire
#   GPIO5 ---[ 220-330 ohm ]--- LED --- GND
#   Potentiometer: outer legs to 3.3 V and GND, wiper to GPIO9
#   (Day 2 convention. On Day 1 the pot was on GPIO8 - if yours still is,
#    set POT_PIN = 8.)
#
# PIN CONFIGURATION
LED_PIN = 5
POT_PIN = 9            # Day 2 convention: pot on GPIO9, LDR on GPIO8
PWM_FREQ = 1000        # 1 kHz - far above the eye's flicker threshold.
                       # Try 5, then raise it until the flicker disappears.
CURVE = False          # True = square the knob reading (finer steps when dim)
FADE_CYCLES = 3
# =============================================================================

from machine import Pin, ADC, PWM
import time

led = PWM(Pin(LED_PIN), freq=PWM_FREQ)
pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)

# duty_u16 takes 0 (never on) to 65535 (always on). Everything between is a
# fraction of each cycle.
print("Part 1 - fading. Watch the LED, not the numbers.")

try:
    for cycle in range(FADE_CYCLES):
        for percent in range(0, 101, 2):
            led.duty_u16(int(percent / 100 * 65535))
            time.sleep_ms(15)
        print("  full brightness (duty 100%)")
        for percent in range(100, -1, -2):
            led.duty_u16(int(percent / 100 * 65535))
            time.sleep_ms(15)
        print("  off (duty 0%)")

    print("")
    print("Part 2 - the knob now sets brightness. Ctrl-C to stop.")
    print("raw      duty_percent")

    last_print = time.ticks_ms()
    while True:
        raw = pot.read_u16()
        if CURVE:
            # squared: the dim end gets finer steps (see the note at the end)
            duty = int((raw / 65535) ** 2 * 65535)
        else:
            duty = raw             # the ADC range and the PWM range both fit
                                   # 0-65535, so no arithmetic is needed at all
        led.duty_u16(duty)
        if time.ticks_diff(time.ticks_ms(), last_print) > 300:
            print("{:<8} {:.0f}".format(raw, duty / 65535 * 100))
            last_print = time.ticks_ms()
        time.sleep_ms(20)

except KeyboardInterrupt:
    led.duty_u16(0)
    led.deinit()                   # release the pin so a later blink.py works
    print("stopped - LED off, PWM released")

# -----------------------------------------------------------------------------
# WORTH SAYING OUT LOUD BEFORE THE END OF THE DAY
#   Brightness here is not linear. Duty 50% does not look half as bright as
#   100%, because the eye responds roughly logarithmically to light. If you
#   ever need perceptually even steps, the duty values have to be curved, not
#   evenly spaced (CURVE = True is the simplest version) — the same problem
#   turns up whenever a physical quantity is mapped onto a human judgement.
# -----------------------------------------------------------------------------
