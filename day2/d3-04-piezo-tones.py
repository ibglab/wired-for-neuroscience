# d3-04-piezo-tones.py  -  Day 2, 15:30-16:45 (D2S8)  ·  Motors & mechanics: the piezo
# =============================================================================
# WHAT IT DOES
#   Makes a piezo buzzer produce tones of a chosen pitch and duration, then
#   plays a few cues that are actually useful in a behavioural task: a short
#   go signal, a low error tone, a two-tone alert, and a rising sweep.
#
#   The point of the session is that you author your own cue rather than copy
#   one — change the numbers in CUES at the bottom and listen to the result.
#
#   It ends by MEASURING your piezo's resonant frequency, with you as the
#   sensor: a slow sweep up, then a slow sweep down, and you press the button
#   each time it sounds loudest.
#
# HOW A PITCH IS MADE
#   PWM again, third use this week. For the LED the FREQUENCY was fixed and the
#   duty varied; for the servo (next: servo.py, servo-pot.py) the pulse WIDTH
#   carries the message. For a tone the frequency IS the message — 440 Hz makes the piezo push air 440 times a
#   second — and duty stays at 50%, the squarest possible wave and the loudest
#   for a given voltage.
#
# WHY SWEEP BOTH WAYS
#   You hear the peak, then you press, and your reaction time (Day 1: about
#   200 ms) passes in between. While you react, the sweep keeps moving. Going
#   UP, your mark lands a little too HIGH; going DOWN, a little too LOW. The
#   error is the same size both ways, so the average of the two cancels it.
#   Half the difference between them is that error — the program converts it
#   back into milliseconds so you can compare it with your Day 1 reaction time.
#
# WIRING
#   GPIO7 ---[ 100 ohm ]--- piezo + ... piezo - --- GND
#   GPIO4 --- button --- GND        (internal pull-up, so pressed reads 0)
#   The resistor limits the current and takes the harshest edge off the sound.
#   The button is the same one as Day 1, on the same pin.
#
# PIN CONFIGURATION
PIEZO_PIN = 7
BUTTON_PIN = 4
VOLUME_DUTY = 32768      # 50% of 65535 - a square wave, loudest for 3.3 V

SWEEP_LOW_HZ = 500       # resonance is usually 2-4 kHz; this brackets it
SWEEP_HIGH_HZ = 5000
SWEEP_MS = 6000          # one pass. Slower = easier to judge the peak
SWEEP_STEPS = 240        # 25 ms per step - smooth enough to sound continuous
PAUSE_MS = 1500          # gap between the up pass and the down pass
DEBOUNCE_MS = 30
# =============================================================================

from machine import Pin, PWM
import time

piezo = PWM(Pin(PIEZO_PIN))
piezo.duty_u16(0)        # silent until asked
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)


def tone(freq_hz, ms):
    """One tone: a pitch, for a length of time."""
    piezo.freq(int(freq_hz))
    piezo.duty_u16(VOLUME_DUTY)
    time.sleep_ms(int(ms))
    piezo.duty_u16(0)


def silence(ms):
    time.sleep_ms(int(ms))


def sweep(from_hz, to_hz, ms, steps=40):
    """A rising or falling tone - much easier to localise than a flat one."""
    piezo.duty_u16(VOLUME_DUTY)
    for i in range(steps + 1):
        piezo.freq(int(from_hz + (to_hz - from_hz) * i / steps))
        time.sleep_ms(int(ms / steps))
    piezo.duty_u16(0)


def wait_for_press():
    """Block until the button goes from released to pressed, then released."""
    while button.value() == 0:          # still held from last time
        time.sleep_ms(DEBOUNCE_MS)
    while button.value() == 1:
        time.sleep_ms(5)
    time.sleep_ms(DEBOUNCE_MS)
    while button.value() == 0:
        time.sleep_ms(5)


def sweep_and_mark(from_hz, to_hz, ms, steps):
    """Sweep like sweep(), but watch the button the whole time.

    Returns the frequency playing at the moment of the LAST press, or None.
    Last press wins, so if you pressed too early you can press again.
    """
    step_ms = ms / steps
    marked_hz = None
    was_pressed = button.value() == 0
    last_edge = time.ticks_ms()
    piezo.duty_u16(VOLUME_DUTY)
    for i in range(steps + 1):
        f = from_hz + (to_hz - from_hz) * i / steps
        piezo.freq(int(f))
        step_end = time.ticks_add(time.ticks_ms(), int(step_ms))
        while time.ticks_diff(step_end, time.ticks_ms()) > 0:
            pressed = button.value() == 0
            now = time.ticks_ms()
            if pressed and not was_pressed and \
                    time.ticks_diff(now, last_edge) > DEBOUNCE_MS:
                marked_hz = f
                last_edge = now
                print("    marked {:5.0f} Hz".format(f))
            was_pressed = pressed
            time.sleep_ms(1)
    piezo.duty_u16(0)
    return marked_hz


def find_resonance():
    """Up once, down once, a mark in each, and the average of the two."""
    print("")
    print("FIND YOUR PIEZO'S RESONANCE")
    print("  Two slow sweeps, {} to {} Hz, {:.0f} s each: up, then down.".format(
        SWEEP_LOW_HZ, SWEEP_HIGH_HZ, SWEEP_MS / 1000))
    print("  Press the button when the sound is LOUDEST. Pressed too early?")
    print("  Press again - the last press in each sweep is the one that counts.")
    print("  Press the button once to start.")
    wait_for_press()
    silence(500)

    print("  sweep UP")
    up_hz = sweep_and_mark(SWEEP_LOW_HZ, SWEEP_HIGH_HZ, SWEEP_MS, SWEEP_STEPS)
    silence(PAUSE_MS)
    print("  sweep DOWN")
    down_hz = sweep_and_mark(SWEEP_HIGH_HZ, SWEEP_LOW_HZ, SWEEP_MS, SWEEP_STEPS)

    print("")
    if up_hz is None or down_hz is None:
        print("  No mark in {} sweep - run it again and press at the peak.".format(
            "the up" if up_hz is None else "the down"))
        return None

    estimate = (up_hz + down_hz) / 2
    # Hz per ms of the sweep: how far the pitch moves while you react
    rate = (SWEEP_HIGH_HZ - SWEEP_LOW_HZ) / SWEEP_MS
    lag_ms = (up_hz - down_hz) / 2 / rate
    print("  up mark       {:5.0f} Hz".format(up_hz))
    print("  down mark     {:5.0f} Hz".format(down_hz))
    print("  ESTIMATE      {:5.0f} Hz   (the average of the two)".format(estimate))
    print("  implied lag   {:5.0f} ms   (half the gap, as time)".format(lag_ms))
    if lag_ms < 0:
        print("  Negative lag: you pressed BEFORE the peak, or heard two peaks.")
    print("")
    print("  Confirm it: a steady tone at the estimate should be the loudest.")
    for f in (estimate - 500, estimate, estimate + 500):
        print("    {:5.0f} Hz".format(f))
        tone(f, 500)
        silence(300)
    return estimate


# Named cues. These are the ones worth having in a behavioural task: short,
# distinguishable from each other, and none of them so long that they overlap
# the response you are trying to measure.
CUES = {
    "go":      lambda: tone(1200, 80),
    "error":   lambda: tone(220, 350),
    "reward":  lambda: (tone(880, 90), silence(60), tone(1320, 140)),
    "alert":   lambda: [(tone(1000, 70), silence(70)) for _ in range(3)],
    "rising":  lambda: sweep(400, 2000, 400),
    "falling": lambda: sweep(2000, 400, 400),
}

try:
    print("Playing each cue twice. Listen for what makes them distinguishable.")
    for name in ("go", "error", "reward", "alert", "rising", "falling"):
        print("  {}".format(name))
        CUES[name]()
        silence(400)
        CUES[name]()
        silence(700)

    print("")
    print("A piezo is loudest near its resonant frequency - usually somewhere")
    print("around 2-4 kHz. Sweeping through it is the fastest way to find out")
    print("where yours is; the sweep will get noticeably louder as it passes.")
    find_resonance()

except KeyboardInterrupt:
    pass
finally:
    piezo.duty_u16(0)
    piezo.deinit()
    print("stopped - piezo released")

# -----------------------------------------------------------------------------
# BEFORE YOU USE A TONE ON AN ANIMAL OR A PERSON
#   Loudness matters and this buzzer is not calibrated. A cue that is merely
#   audible is enough for a task; a cue that makes people flinch is a
#   confound, not a stronger signal. Keep tones short, and never point one
#   at an ear at close range.
#
# THINGS TO TRY
#   - Run it three times. How far apart are your estimates? That spread, not
#     the number of digits printed, is how precisely you have measured it.
#   - Halve SWEEP_MS. The implied lag should stay about the same in ms, but
#     the gap between the up and down marks (in Hz) should double. Why?
#   - Swap partners. Do two people get the same resonance? The same lag?
# -----------------------------------------------------------------------------
