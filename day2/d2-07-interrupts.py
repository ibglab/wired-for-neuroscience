# d2-07-interrupts.py  -  Day 2, 14:15-14:45 (D2S7)  ·  Interrupts vs polling (live demo)
# =============================================================================
# THE TWO WAYS TO NOTICE SOMETHING HAPPENED
#   POLLING     your loop keeps asking "has it happened yet?"
#               — simple, predictable, and it misses anything that starts and
#                 finishes between two asks.
#   INTERRUPT   the pin change itself interrupts whatever the ESP32 was doing
#               and runs a short handler
#               — catches fast events, but the handler must be tiny, and any
#                 variable it shares with the main loop needs care.
#
# WHAT THIS PROGRAM DOES
#   Counts the SAME input both ways at once and prints the two totals side by
#   side. Then it deliberately makes the polling loop slow — the way a real
#   program gets slow, by doing work — and you watch the polled count fall
#   behind while the interrupt count stays right.
#
#   Press the button quickly, or wave through the beam fast, and compare.
#
# WIRING - either input works
#   GPIO4 --- button --- GND     (internal pull-up)
#   or the beam-break receiver OUT --- GPIO15, and set INPUT_PIN = 15
#
# PIN CONFIGURATION
INPUT_PIN = 4
ACTIVE_VALUE = 0          # pressed/broken reads 0 with a pull-up
SLOW_WORK_MS = 120        # the "busy" the loop does in phase 2
PHASE_SECONDS = 15
# =============================================================================

from machine import Pin
import machine
import time

pin = Pin(INPUT_PIN, Pin.IN, Pin.PULL_UP)

presses = 0
last_irq_ms = 0
DEBOUNCE_MS = 30


def on_edge(p):
    """Interrupt handler. Keep it SHORT: no printing, no allocation, no sleep.

    Everything this function does happens with the main program frozen, so a
    slow handler here is worse than a slow loop out there.
    """
    global presses, last_irq_ms
    now = time.ticks_ms()
    if time.ticks_diff(now, last_irq_ms) > DEBOUNCE_MS:
        presses += 1
        last_irq_ms = now


# The handler runs on the falling edge: the moment the pin goes from 1 to 0.
pin.irq(trigger=Pin.IRQ_FALLING, handler=on_edge)

polled_count = 0
last_state = pin.value()


def poll_once():
    global polled_count, last_state
    state = pin.value()
    if state != last_state:
        last_state = state
        if state == ACTIVE_VALUE:
            polled_count += 1


def run_phase(name, busy_ms):
    global polled_count, presses
    polled_count = 0
    # presses is shared with the handler. Reset it with interrupts switched
    # off for those few lines, so a press cannot land half-way through.
    st = machine.disable_irq()
    presses = 0
    machine.enable_irq(st)
    print("")
    print("--- {} - {} seconds. Press as fast as you can. ---".format(name, PHASE_SECONDS))
    end = time.ticks_add(time.ticks_ms(), PHASE_SECONDS * 1000)
    while time.ticks_diff(end, time.ticks_ms()) > 0:
        poll_once()
        if busy_ms:
            # Stand-in for real work: reading a sensor, writing a log row,
            # updating a display. During this the loop is blind; the interrupt
            # is not.
            time.sleep_ms(busy_ms)
        else:
            time.sleep_ms(1)
    st = machine.disable_irq()      # read the shared counter safely
    n = presses
    machine.enable_irq(st)
    print("polled: {}    interrupt: {}".format(polled_count, n))
    return polled_count, n


try:
    print("Counting GPIO{} two ways at once.".format(INPUT_PIN))
    fast = run_phase("PHASE 1: a fast, empty loop", 0)
    slow = run_phase("PHASE 2: the same loop, now busy {} ms per pass"
                     .format(SLOW_WORK_MS), SLOW_WORK_MS)

    print("")
    print("Phase 1 - a loop with nothing to do usually keeps up.")
    print("Phase 2 - polled {} vs interrupt {}.".format(slow[0], slow[1]))
    if slow[1] > slow[0]:
        print("The polling loop missed {} presses. It was asleep when they"
              .format(slow[1] - slow[0]))
        print("happened, and nothing in the code will ever tell you that.")
    else:
        print("Nothing was missed this time - press faster, or raise")
        print("SLOW_WORK_MS, until it is.")
    print("")
    print("For your project: does your event need an interrupt, or is your")
    print("loop fast enough? You can now answer that with a measurement.")

except KeyboardInterrupt:
    print("stopped")
finally:
    pin.irq(handler=None)      # always detach the handler when you are done
