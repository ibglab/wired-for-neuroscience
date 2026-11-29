# d3-05-closed-loop.py  -  Day 3, extra (not a scheduled session)  ·  Closed-loop mini-build
# =============================================================================
# WHAT IT DOES
#   Closes the loop for the first time: a sensor threshold fires an output.
#   Cover the LDR (or press the FSR) and the LED lights, the piezo sounds, and
#   the servo gate opens; release it and everything resets after a refractory
#   period.
#
#   Every part of this you have already built. What is new is that the output
#   is driven BY the sensor rather than by you.
#
# THE PATTERN, WHICH IS THE WHOLE POINT
#       sensor  ->  event rule  ->  actuator
#   The event rule is the state machine from yesterday. The actuator fires on
#   the TRANSITION into "triggered", not on every reading above threshold —
#   otherwise the servo hums continuously and the tone never stops.
#
# CHOOSE YOUR OUTPUTS
#   Set any of USE_LED / USE_PIEZO / USE_SERVO to False. The servo needs its
#   own 5 V supply and a joined ground; leave USE_SERVO = False if you have
#   not been handed one.
#
# WIRING
#   3.3 V --- LDR/FSR --- GPIO8 --- 10 kohm --- GND
#   GPIO5 ---[ 220-330 ohm ]--- LED --- GND
#   GPIO7 ---[ 100 ohm ]--- piezo --- GND
#   GPIO21 --- servo signal;  servo + and - to the 5 V supply, grounds joined
#
# PIN CONFIGURATION
SENSOR_PIN = 8
LED_PIN = 5
PIEZO_PIN = 7
SERVO_PIN = 21

USE_LED = True
USE_PIEZO = True
USE_SERVO = False

BASELINE_SECONDS = 4
NOISE_MULTIPLIER = 6
RELEASE_FRACTION = 0.5
SAMPLE_PERIOD_MS = 10
MIN_EVENT_MS = 40
REFRACTORY_MS = 600
GATE_CLOSED_DEG = 20
GATE_OPEN_DEG = 110
GATE_OPEN_MS = 1200
DIRECTION = "down"
# =============================================================================

from machine import Pin, ADC, PWM
import time

adc = ADC(Pin(SENSOR_PIN))
adc.atten(ADC.ATTN_11DB)

led = Pin(LED_PIN, Pin.OUT) if USE_LED else None
piezo = PWM(Pin(PIEZO_PIN)) if USE_PIEZO else None
if piezo:
    piezo.duty_u16(0)
servo = PWM(Pin(SERVO_PIN), freq=50) if USE_SERVO else None


def servo_angle(deg):
    if not servo:
        return
    pulse_us = 500 + (2500 - 500) * max(0, min(180, deg)) / 180
    servo.duty_u16(int(pulse_us / 20000 * 65535))


def cue_on():
    if led:
        led.value(1)
    if piezo:
        piezo.freq(1200)
        piezo.duty_u16(32768)
    servo_angle(GATE_OPEN_DEG)


def cue_off():
    if led:
        led.value(0)
    if piezo:
        piezo.duty_u16(0)
    servo_angle(GATE_CLOSED_DEG)


# --- baseline, exactly as on Day 2 ------------------------------------------
print("Measuring baseline for {} s - hands off.".format(BASELINE_SECONDS))
samples = []
t_end = time.ticks_add(time.ticks_ms(), BASELINE_SECONDS * 1000)
while time.ticks_diff(t_end, time.ticks_ms()) > 0:
    samples.append(adc.read_u16())
    time.sleep_ms(SAMPLE_PERIOD_MS)

baseline = sum(samples) // len(samples)
spread = max(samples) - min(samples)
if spread < 200:
    spread = 200

if DIRECTION == "down":
    on_t = baseline - spread * NOISE_MULTIPLIER
    off_t = baseline - spread * NOISE_MULTIPLIER * RELEASE_FRACTION
    crossed = lambda v: v < on_t
    released = lambda v: v > off_t
else:
    on_t = baseline + spread * NOISE_MULTIPLIER
    off_t = baseline + spread * NOISE_MULTIPLIER * RELEASE_FRACTION
    crossed = lambda v: v > on_t
    released = lambda v: v < off_t

print("baseline {}  on {}  off {}".format(baseline, int(on_t), int(off_t)))
print("outputs: LED {}  piezo {}  servo {}".format(USE_LED, USE_PIEZO, USE_SERVO))
print("")
print("timestamp_ms,sensor,value")

cue_off()
time.sleep_ms(400)

ARMED, TRIGGERED, REFRACTORY = "armed", "triggered", "refractory"
state = ARMED
state_since = time.ticks_ms()
start = state_since
cue_started = None
events = 0

try:
    while True:
        now = time.ticks_ms()
        t = time.ticks_diff(now, start)
        value = adc.read_u16()
        held = time.ticks_diff(now, state_since)

        if state == ARMED:
            if crossed(value):
                state, state_since = TRIGGERED, now
                events += 1
                cue_on()
                cue_started = now
                print("{},event_start,{}   # event {} - cue fired".format(t, value, events))

        elif state == TRIGGERED:
            # The cue has its own timing, independent of how long the sensor
            # stays crossed. A gate that stays open while a paw rests on the
            # pad is a different experiment from one that opens for 1.2 s.
            if cue_started and time.ticks_diff(now, cue_started) > GATE_OPEN_MS:
                cue_off()
                cue_started = None
            if released(value):
                if held >= MIN_EVENT_MS:
                    print("{},event_end,{}   # lasted {} ms".format(t, value, held))
                    state, state_since = REFRACTORY, now
                else:
                    events -= 1
                    cue_off()
                    print("{},event_rejected,{}   # only {} ms".format(t, value, held))
                    state, state_since = ARMED, now

        elif state == REFRACTORY:
            if cue_started and time.ticks_diff(now, cue_started) > GATE_OPEN_MS:
                cue_off()
                cue_started = None
            if held >= REFRACTORY_MS and released(value):
                state, state_since = ARMED, now
                print("{},state,armed".format(t))

        time.sleep_ms(SAMPLE_PERIOD_MS)

except KeyboardInterrupt:
    cue_off()
    if piezo:
        piezo.deinit()
    if servo:
        time.sleep_ms(400)
        servo.deinit()
    print("")
    print("stopped - {} events, each one triggered by the sensor".format(events))
