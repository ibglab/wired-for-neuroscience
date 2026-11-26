# logger.py  -  ESP-2026 starter program 7 of 7
# =============================================================================
# WHAT IT DOES
#   Records a sensor to a CSV file on the board's own flash memory, ten times a
#   second, and marks every button press in the same file on the same timeline.
#   This is the piece that turns a demonstration into an experiment: without a
#   saved file you have a device that reacts, not a device that measures.
#
#   Every row is:   ms_since_start , event , value
#     "sample" rows are the periodic sensor readings
#     "press"  rows are button events, value = the reading at that instant
#
# HOW TO GET YOUR DATA BACK OFF THE BOARD
#   Stop the program, then in the REPL type:
#       import logger
#       logger.dump()               # prints the whole file
#       logger.summary()            # rows, duration, min/max
#       logger.erase()              # start a fresh recording
#   Or use the MicroPico file explorer to download esp2026_log.csv, which is
#   what you want before analysing anything in Python or a spreadsheet.
#
# WIRING - the analog_read.py divider plus the button.py button
#   GPIO8  --- sensor node of the voltage divider
#   GPIO4  --- button to GND (internal pull-up, so pressed reads 0)
#   GPIO5  --- LED through a 220 ohm resistor (blinks when a row is written)
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
ANALOG_PIN = 8
BUTTON_PIN = 4
LED_PIN = 5
LOG_FILE = "esp2026_log.csv"
SAMPLE_PERIOD_MS = 100     # 10 samples per second
FLUSH_EVERY = 20           # write to flash after this many rows
DEBOUNCE_MS = 30
# =============================================================================

from machine import Pin, ADC
import time


def dump():
    """Print the whole log file."""
    try:
        with open(LOG_FILE) as f:
            print(f.read())
    except OSError:
        print("no log file yet - run this program first")


def summary():
    """Print how much was recorded, without printing every row."""
    try:
        rows = 0
        presses = 0
        lowest = None
        highest = None
        first_ms = None
        last_ms = None
        with open(LOG_FILE) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("ms_since_start"):
                    continue
                parts = line.split(",")
                if len(parts) != 3:
                    continue
                ms, event, value = int(parts[0]), parts[1], int(parts[2])
                rows += 1
                if event == "press":
                    presses += 1
                if lowest is None or value < lowest:
                    lowest = value
                if highest is None or value > highest:
                    highest = value
                if first_ms is None:
                    first_ms = ms
                last_ms = ms
        if rows == 0:
            print("log file is empty")
            return
        print("{} rows, {} button presses".format(rows, presses))
        print("{:.1f} seconds recorded".format((last_ms - first_ms) / 1000))
        print("values from {} to {}".format(lowest, highest))
    except OSError:
        print("no log file yet - run this program first")


def erase():
    """Delete the log file so the next run starts clean."""
    import os
    try:
        os.remove(LOG_FILE)
        print("erased {}".format(LOG_FILE))
    except OSError:
        print("nothing to erase")


def record():
    """Record until you press Ctrl-C."""
    adc = ADC(Pin(ANALOG_PIN))
    adc.atten(ADC.ATTN_11DB)
    button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
    led = Pin(LED_PIN, Pin.OUT)

    # "a" appends, so a second run adds to the file instead of replacing it.
    # Call erase() first if you want a clean recording.
    f = open(LOG_FILE, "a")

    # Write the header only if the file is new/empty, so appending twice does
    # not leave a header stranded in the middle of the data.
    if f.tell() == 0:
        f.write("ms_since_start,event,value\n")

    start_ms = time.ticks_ms()
    next_sample_ms = start_ms
    rows_since_flush = 0
    rows = 0
    presses = 0
    last_state = button.value()
    last_change_ms = start_ms

    print("recording to {} - press the button to mark events".format(LOG_FILE))
    print("Ctrl-C to stop")

    try:
        while True:
            now = time.ticks_ms()
            elapsed = time.ticks_diff(now, start_ms)

            # --- button events, checked as often as possible ---------------
            state = button.value()
            if state != last_state and time.ticks_diff(now, last_change_ms) > DEBOUNCE_MS:
                last_change_ms = now
                last_state = state
                if state == 0:
                    presses += 1
                    f.write("{},press,{}\n".format(elapsed, adc.read_u16()))
                    rows += 1
                    rows_since_flush += 1
                    led.value(1)
                    print("press {} at {} ms".format(presses, elapsed))
                else:
                    led.value(0)

            # --- periodic samples, on a fixed schedule ---------------------
            # Scheduling against next_sample_ms rather than sleeping for
            # SAMPLE_PERIOD_MS keeps the sample rate from drifting slower as
            # the work inside the loop takes its own time.
            if time.ticks_diff(now, next_sample_ms) >= 0:
                f.write("{},sample,{}\n".format(elapsed, adc.read_u16()))
                rows += 1
                rows_since_flush += 1
                next_sample_ms = time.ticks_add(next_sample_ms, SAMPLE_PERIOD_MS)

            # --- push to flash now and then --------------------------------
            # Written rows sit in memory until flushed.  Flushing every row is
            # slow and wears the flash; never flushing loses everything if the
            # board resets.  Every couple of seconds is a reasonable middle.
            if rows_since_flush >= FLUSH_EVERY:
                f.flush()
                rows_since_flush = 0

            time.sleep_ms(1)

    except KeyboardInterrupt:
        f.flush()
        f.close()
        led.value(0)
        print("")
        print("stopped - {} rows written, {} presses".format(rows, presses))
        print("run logger.summary() or logger.dump() to look at the data")


# Running this file starts a recording.  Importing it (import logger) gives you
# dump(), summary() and erase() without recording anything.
if __name__ == "__main__":
    record()
