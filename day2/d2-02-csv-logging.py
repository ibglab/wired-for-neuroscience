# d2-02-csv-logging.py  -  Day 2, 09:20-10:00 (D2S2)  ·  Analog sensing and live logging
# =============================================================================
# WHAT IT DOES
#   Reads the potentiometer and the LDR (two dividers, both on ADC1) on a
#   fixed schedule and prints rows in one fixed format:
#
#       timestamp_ms,sensor,value
#       1022,pot,512
#       1074,pot,498
#
#   Every sensor for the rest of the week uses this same three-column shape.
#   One format means one plotting script, one spreadsheet import, and one
#   conversation about what a row means — instead of a new one per sensor.
#
#   The same rows are also appended to a file on the board's flash, so the
#   session survives closing the terminal.
#
# THE BASELINE READINGS THE DELIVERABLE ASKS FOR
#   Run it, hold the sensor in a known state for ten seconds, and write down
#   the label and the value: "dark 61000", "room light 34000", "lamp 8000".
#   Those two labelled numbers are what every threshold later this week is
#   derived from — without them, a threshold is just a number someone guessed.
#
# WIRING
#   LDR divider: 3.3 V -- LDR -- GPIO8 -- 10k -- GND
#   Potentiometer: outer legs to 3.3 V and GND, wiper to GPIO9
#   New convention from today, all week: LDR on GPIO8, pot on GPIO9, FSR on
#   GPIO10. (On Day 1 the pot was on GPIO8 and the LDR on GPIO9 - rewire.)
#
# PIN CONFIGURATION
POT_PIN = 9            # ADC1 only: GPIO1-GPIO10
LDR_PIN = 8            # set to None if you have not wired the LDR divider
SAMPLE_PERIOD_MS = 50  # 20 rows per second per sensor
LOG_FILE = "d2_log.csv"
FLUSH_EVERY = 40
# =============================================================================

from machine import Pin, ADC
import time

channels = []
pot = ADC(Pin(POT_PIN))
pot.atten(ADC.ATTN_11DB)
channels.append(("pot", pot))

if LDR_PIN is not None:
    ldr = ADC(Pin(LDR_PIN))
    ldr.atten(ADC.ATTN_11DB)
    channels.append(("ldr", ldr))

f = open(LOG_FILE, "a")
if f.tell() == 0:
    f.write("timestamp_ms,sensor,value\n")

print("timestamp_ms,sensor,value")

start = time.ticks_ms()
next_sample = start
rows = 0
since_flush = 0

try:
    while True:
        now = time.ticks_ms()
        if time.ticks_diff(now, next_sample) >= 0:
            t = time.ticks_diff(now, start)
            for name, adc in channels:
                row = "{},{},{}".format(t, name, adc.read_u16())
                print(row)
                f.write(row + "\n")
                rows += 1
                since_flush += 1

            # Schedule against the previous target, not against "now", so the
            # sample rate does not drift slower as the loop does its work.
            next_sample = time.ticks_add(next_sample, SAMPLE_PERIOD_MS)

            if since_flush >= FLUSH_EVERY:
                f.flush()
                since_flush = 0

        time.sleep_ms(1)

except KeyboardInterrupt:
    f.flush()
    f.close()
    print("")
    print("stopped - {} rows written to {}".format(rows, LOG_FILE))
    print("read it back with:  print(open('{}').read())".format(LOG_FILE))
