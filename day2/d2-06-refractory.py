# d2-06-refractory.py  -  Day 2, extra for D2S6  ·  One beam: armed -> triggered -> refractory
#
#   The session program is d2-06-state-machine.py (two beams, which way did it
#   cross?). This one needs only one beam pair, and is the pattern the Day 4
#   event detector (and several projects) build on.
# =============================================================================
# WHY A STATE MACHINE RATHER THAN AN "IF"
#   A bare `if beam is broken: count += 1` inside a fast loop counts one hand
#   wave several hundred times, because the beam stays broken for as long as
#   the hand is there. Adding a `sleep` after each count hides the problem and
#   makes the timing wrong.
#
#   The fix is to give the detector a MEMORY of what it is currently doing:
#
#       ARMED      waiting for something to happen
#       TRIGGERED  something is happening; the event has started
#       REFRACTORY too soon to accept another one; ignore the input
#       (back to ARMED)
#
#   "Refractory" is borrowed from exactly where you think it is: after a
#   neuron fires, it cannot fire again for a fixed time however hard you push
#   it. The same trick makes a counter trustworthy.
#
# WHAT THIS PROGRAM DOES
#   Runs that state machine on the beam-break, logs every transition with a
#   timestamp, and reports the duration of each completed event.
#
# WIRING - unchanged from the last block
#   Beam receiver OUT --- GPIO15,  emitter and receiver powered from 3.3 V
#   GPIO5 ---[ 220-330 ohm ]--- LED --- GND   (lights while TRIGGERED)
#
# PIN CONFIGURATION
BEAM_PIN = 15
LED_PIN = 5
BEAM_PULLUP = True
BROKEN_VALUE = 0
MIN_EVENT_MS = 30        # shorter than this is bounce, not a crossing
REFRACTORY_MS = 250      # ignore everything for this long after an event
# =============================================================================

from machine import Pin
import time

beam = Pin(BEAM_PIN, Pin.IN, Pin.PULL_UP if BEAM_PULLUP else None)
led = Pin(LED_PIN, Pin.OUT)

ARMED, TRIGGERED, REFRACTORY = "armed", "triggered", "refractory"

state = ARMED
state_since = time.ticks_ms()
start = state_since
events = 0
rejected = 0


def go(new_state, now, note=""):
    global state, state_since
    t = time.ticks_diff(now, start)
    print("{},state,{}   # {}".format(t, new_state, note) if note
          else "{},state,{}".format(t, new_state))
    state = new_state
    state_since = now


print("State machine on GPIO{}.  armed -> triggered -> refractory -> armed"
      .format(BEAM_PIN))
print("timestamp_ms,sensor,value")
go(ARMED, time.ticks_ms(), "waiting")

try:
    while True:
        now = time.ticks_ms()
        broken = (beam.value() == BROKEN_VALUE)
        held = time.ticks_diff(now, state_since)

        if state == ARMED:
            if broken:
                led.value(1)
                go(TRIGGERED, now, "beam broken")

        elif state == TRIGGERED:
            if not broken:
                led.value(0)
                if held >= MIN_EVENT_MS:
                    events += 1
                    print("{},event,{}   # event {} lasted {} ms"
                          .format(time.ticks_diff(now, start), held, events, held))
                    go(REFRACTORY, now, "counted")
                else:
                    rejected += 1
                    print("{},event_rejected,{}   # only {} ms - bounce"
                          .format(time.ticks_diff(now, start), held, held))
                    go(ARMED, now, "too short to count")

        elif state == REFRACTORY:
            if held >= REFRACTORY_MS:
                go(ARMED, now, "ready again")

        time.sleep_ms(1)

except KeyboardInterrupt:
    led.value(0)
    print("")
    print("stopped - {} events counted, {} rejected as bounce"
          .format(events, rejected))
    print("")
    print("Try REFRACTORY_MS = 2000 and wave twice quickly. The second wave")
    print("vanishes. A refractory period does not only remove false counts —")
    print("it also sets the fastest real rate your instrument can report.")
