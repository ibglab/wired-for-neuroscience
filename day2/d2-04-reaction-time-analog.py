# d2-04-reaction-time-analog.py  -  Day 2, 11:00-11:45 (D2S4)  ·  Timing lab
# =============================================================================
# WHAT IT DOES
#   Yesterday's reaction-time task, with the button replaced by this morning's
#   analog event detector. The response is now a threshold crossing — a press
#   on the FSR, or a hand over the LDR — instead of a clean digital edge.
#
#   The task is identical. The measurement is not, and the difference is the
#   point of the session.
#
# WHAT TO ARGUE ABOUT AFTERWARDS
#   - The threshold sits somewhere in the middle of the press. Moving it moves
#     every reaction time you record. Run the same participant twice with two
#     different thresholds and see how much you can shift the answer.
#   - The loop samples every SAMPLE_PERIOD_MS. Nothing faster than that can be
#     resolved, whatever the printed digits suggest.
#   - So: a number printed to the millisecond is not accurate to a millisecond.
#     Report your sampling period next to your median, always.
#
# WIRING
#   3.3 V --- LDR --- GPIO8 --- 10 kohm --- GND
#   or, if your bench has an FSR: 3.3 V --- FSR --- GPIO10 --- 10 kohm --- GND
#   (then set SENSOR_PIN = 10 and DIRECTION = "up")
#   GPIO5 ---[ 220-330 ohm ]--- LED --- GND
#
# PIN CONFIGURATION
SENSOR_PIN = 8
LED_PIN = 5
TRIALS = 10
MIN_WAIT_MS = 1000
MAX_WAIT_MS = 3000
SAMPLE_PERIOD_MS = 5       # the finest gap this instrument can resolve
BASELINE_SECONDS = 4
NOISE_MULTIPLIER = 6
FALSE_START_MS = 100
RESPONSE_TIMEOUT_MS = 3000
DIRECTION = "down"
# =============================================================================

from machine import Pin, ADC
import time
import urandom

adc = ADC(Pin(SENSOR_PIN))
adc.atten(ADC.ATTN_11DB)
led = Pin(LED_PIN, Pin.OUT)

print("Measuring baseline for {} s - hands off the sensor.".format(BASELINE_SECONDS))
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
    threshold = baseline - spread * NOISE_MULTIPLIER
    responded = lambda v: v < threshold
    back_home = lambda v: v > threshold + spread
else:
    threshold = baseline + spread * NOISE_MULTIPLIER
    responded = lambda v: v > threshold
    back_home = lambda v: v < threshold - spread

print("baseline {}  noise {}  threshold {}".format(baseline, spread, int(threshold)))
print("sampling every {} ms - this is your timing resolution".format(SAMPLE_PERIOD_MS))
print("")
print("trial,reaction_ms,note")

results = []
false_starts = 0
misses = 0

for trial in range(1, TRIALS + 1):
    led.value(0)

    # Wait for the sensor to be back at rest before arming the trial.
    while not back_home(adc.read_u16()):
        time.sleep_ms(SAMPLE_PERIOD_MS)
    time.sleep_ms(300)

    wait_ms = MIN_WAIT_MS + urandom.getrandbits(11) % (MAX_WAIT_MS - MIN_WAIT_MS)

    jumped = False
    wait_start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), wait_start) < wait_ms:
        if responded(adc.read_u16()):
            jumped = True
            break
        time.sleep_ms(SAMPLE_PERIOD_MS)

    if jumped:
        false_starts += 1
        print("{},,responded before the cue".format(trial))
        time.sleep_ms(600)
        continue

    led.value(1)
    cue_at = time.ticks_ms()

    rt = None
    while time.ticks_diff(time.ticks_ms(), cue_at) < RESPONSE_TIMEOUT_MS:
        if responded(adc.read_u16()):
            rt = time.ticks_diff(time.ticks_ms(), cue_at)
            break
        time.sleep_ms(SAMPLE_PERIOD_MS)

    led.value(0)

    if rt is None:
        misses += 1
        print("{},,no response".format(trial))
    elif rt < FALSE_START_MS:
        false_starts += 1
        print("{},{},too fast to be a real response".format(trial, rt))
    else:
        results.append(rt)
        print("{},{},".format(trial, rt))

print("")
if results:
    ordered = sorted(results)
    print("{} valid trials, median {} ms (range {}-{})"
          .format(len(results), ordered[len(ordered) // 2], ordered[0], ordered[-1]))
else:
    print("no valid trials")
print("{} false starts, {} misses".format(false_starts, misses))
print("")
print("Compare with yesterday's button version. If the numbers differ, the")
print("participant did not get slower - your instrument did.")
