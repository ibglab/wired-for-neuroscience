# d2-03-threshold-events.py  -  Day 2, 10:00-10:45 (D2S3)  ·  Event detection from an analog signal
# =============================================================================
# THE PROBLEM
#   A sensor gives you a continuous number. An experiment needs discrete
#   events: this happened, at this time, for this long. Turning one into the
#   other is a decision you make, not something the sensor does for you.
#
# WHAT THIS PROGRAM DOES
#   1. Measures YOUR sensor's baseline and noise for a few seconds.
#   2. Derives two thresholds from that measurement, not from a magic number.
#   3. Watches for crossings and logs each event's start, end and duration in
#      the same CSV format as this morning.
#
# WHY TWO THRESHOLDS (HYSTERESIS)
#   With one threshold, a signal sitting right at it flickers across the line
#   with every bit of noise, and one real event is logged as forty. So: the
#   event STARTS when the signal passes the far threshold, and only ENDS when
#   it comes back past a nearer one. The gap between them has to be bigger
#   than the noise — which is why we measure the noise first.
#
# WIRING - the LDR divider from this morning (D2S2)
#   3.3 V --- LDR --- GPIO8 --- 10 kohm --- GND
#   (an FSR works here too - same divider, different part. Workshop convention:
#    FSR on GPIO10, so set SENSOR_PIN = 10 and DIRECTION = "up", since pressing
#    an FSR at the top of the divider RAISES the voltage)
#
# PIN CONFIGURATION
SENSOR_PIN = 8
BASELINE_SECONDS = 5
NOISE_MULTIPLIER = 6      # how far past the noise the ON threshold sits
RELEASE_FRACTION = 0.5    # OFF threshold, as a fraction of the ON distance
SAMPLE_PERIOD_MS = 20
MIN_EVENT_MS = 50         # anything shorter is noise, not an event
DIRECTION = "down"        # "down" = covering the LDR (value falls)
# =============================================================================

from machine import Pin, ADC
import time

adc = ADC(Pin(SENSOR_PIN))
adc.atten(ADC.ATTN_11DB)

# --- Step 1: measure this sensor, in this room, right now -------------------
print("Measuring baseline for {} s - leave the sensor ALONE."
      .format(BASELINE_SECONDS))

samples = []
t_end = time.ticks_add(time.ticks_ms(), BASELINE_SECONDS * 1000)
while time.ticks_diff(t_end, time.ticks_ms()) > 0:
    samples.append(adc.read_u16())
    time.sleep_ms(SAMPLE_PERIOD_MS)

baseline = sum(samples) // len(samples)
spread = max(samples) - min(samples)          # a plain, honest noise estimate
if spread < 200:
    spread = 200                              # never trust a zero noise floor

# --- Step 2: derive the thresholds from that measurement --------------------
if DIRECTION == "down":
    on_threshold = baseline - spread * NOISE_MULTIPLIER
    off_threshold = baseline - spread * NOISE_MULTIPLIER * RELEASE_FRACTION
    crossed = lambda v: v < on_threshold
    released = lambda v: v > off_threshold
else:
    on_threshold = baseline + spread * NOISE_MULTIPLIER
    off_threshold = baseline + spread * NOISE_MULTIPLIER * RELEASE_FRACTION
    crossed = lambda v: v > on_threshold
    released = lambda v: v < off_threshold

print("baseline {}   noise spread {}".format(baseline, spread))
print("event starts past {}   ends back past {}"
      .format(int(on_threshold), int(off_threshold)))
print("")
print("Write those four numbers down - they are your justification when")
print("someone asks why the threshold is where it is.")
print("")
print("timestamp_ms,sensor,value")

# --- Step 3: detect, and log ------------------------------------------------
start_ms = time.ticks_ms()
in_event = False
event_start = 0
peak = baseline
count = 0

try:
    while True:
        value = adc.read_u16()
        now = time.ticks_diff(time.ticks_ms(), start_ms)

        if not in_event and crossed(value):
            in_event = True
            event_start = now
            peak = value
            print("{},event_start,{}".format(now, value))

        elif in_event:
            if (DIRECTION == "down" and value < peak) or \
               (DIRECTION == "up" and value > peak):
                peak = value
            if released(value):
                duration = now - event_start
                in_event = False
                if duration >= MIN_EVENT_MS:
                    count += 1
                    print("{},event_end,{}".format(now, value))
                    print("{},event,{}   # event {}, {} ms, peak {}"
                          .format(now, duration, count, duration, peak))
                else:
                    print("{},event_rejected,{}   # only {} ms"
                          .format(now, duration, duration))

        time.sleep_ms(SAMPLE_PERIOD_MS)

except KeyboardInterrupt:
    print("")
    print("stopped - {} events accepted".format(count))
    print("Sampling every {} ms means an event shorter than that can be missed"
          .format(SAMPLE_PERIOD_MS))
    print("entirely. That number is a property of your instrument - report it.")
