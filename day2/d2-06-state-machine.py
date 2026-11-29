# d2-06-state-machine.py  -  Day 2, 13:30-14:15 (D2S6)  ·  State machines: which way did it cross?
# =============================================================================
# THE PROBLEM
#   Two beam-breaks a few cm apart across a doorway. Something crosses: did it
#   go A -> B, B -> A, or poke its nose in and back out? Written as nested
#   ifs on "last_a" and "last_b", the answer is code nobody can read.
#
# THE STATE MACHINE (as on the slides)
#
#       START       both beams intact
#       POKE        the first beam is broken            (it sets the direction)
#       CROSSING_1  both beams broken
#       CROSSING_2  only the second beam is broken
#
#   START      -- a beam breaks ------------------> POKE      (remember which)
#   POKE       -- first beam intact again --------> START     report "peek"
#   POKE       -- second beam breaks -------------> CROSSING_1
#   CROSSING_1 -- first beam intact --------------> CROSSING_2
#   CROSSING_1 -- second beam intact -------------> POKE      (backed out)
#   CROSSING_2 -- first beam broken again --------> CROSSING_1
#   CROSSING_2 -- second beam intact -------------> START     report "crossed"
#
#   Each state has one small function that decides the next state. The main
#   loop does nothing clever: it reads one beam at a time and, whenever a beam
#   changes, hands the old and new pair of states to the machine.
#
# WIRING - the d2-05 beam-break, twice
#   Beam A receiver OUT (white) --- GPIO15     emitter + receiver from 3.3 V
#   Beam B receiver OUT (white) --- GPIO16     emitter + receiver from 3.3 V
#   GPIO5 ---[ 220-330 ohm ]--- LED --- GND    (lit while something is in the gate)
#   Line the two pairs up parallel, a few cm apart, and tape them down.
#   Only one beam pair? Borrow a second from the next bench, or use the button
#   on GPIO4 as beam B: set BEAM_B_PIN = 4.
#
# PIN CONFIGURATION
BEAM_A_PIN = 15
BEAM_B_PIN = 16
LED_PIN = 5
BEAM_PULLUP = True
BROKEN_VALUE = 0       # what a receiver reads while its beam is blocked
DEBOUNCE_MS = 20
# =============================================================================

from machine import Pin
import time

NAMES = ("a", "b")


class Crossing:
    START, POKE, CROSSING_1, CROSSING_2 = range(4)
    STATE_NAMES = ("start", "poke", "crossing_1", "crossing_2")

    def __init__(self, report):
        self.state = self.START
        self.first = None              # index of the beam that broke first
        self.report = report           # called with one word: "peek"/"crossed"
        self.actions = {
            self.START:      self.on_start,
            self.POKE:       self.on_poke,
            self.CROSSING_1: self.on_cross_1,
            self.CROSSING_2: self.on_cross_2,
        }

    def update(self, old, new):
        """old, new: [a_broken, b_broken] before and after ONE beam changed."""
        action = self.actions[self.state]
        self.state = action(old, new)

    def first_changed(self, old, new):
        return old[self.first] != new[self.first]

    # --- one function per state: look at what changed, return the next state

    def on_start(self, old, new):
        if True not in new:            # a beam came back intact: nothing to do
            return self.START
        self.first = new.index(True)   # the beam that broke first
        return self.POKE

    def on_poke(self, old, new):
        if self.first_changed(old, new):     # first beam intact again
            self.report("peek")
            return self.START
        return self.CROSSING_1               # second beam broke too

    def on_cross_1(self, old, new):
        if self.first_changed(old, new):     # first beam intact
            return self.CROSSING_2
        return self.POKE                     # second beam intact: backed out

    def on_cross_2(self, old, new):
        if self.first_changed(old, new):     # first beam broken again
            return self.CROSSING_1
        self.report("crossed")               # second beam intact: through
        return self.START


pull = Pin.PULL_UP if BEAM_PULLUP else None
beams = [Pin(BEAM_A_PIN, Pin.IN, pull), Pin(BEAM_B_PIN, Pin.IN, pull)]
led = Pin(LED_PIN, Pin.OUT)

start = time.ticks_ms()
counts = {"crossed_ab": 0, "crossed_ba": 0, "peek_a": 0, "peek_b": 0}


def stamp():
    return time.ticks_diff(time.ticks_ms(), start)


def report(what):
    if what == "crossed":
        label = "crossed_ab" if sm.first == 0 else "crossed_ba"
    else:
        label = "peek_" + NAMES[sm.first]
    counts[label] += 1
    print("{},{},{}   # {} so far".format(stamp(), label, 1, counts[label]))


sm = Crossing(report)

states = [beams[0].value() == BROKEN_VALUE, beams[1].value() == BROKEN_VALUE]
last_change = [start, start]

print("Two beams: A on GPIO{}, B on GPIO{}.  Cross the gate both ways, and poke."
      .format(BEAM_A_PIN, BEAM_B_PIN))
if True in states:
    print("Warning: a beam reads broken at the start - check alignment.")
print("timestamp_ms,sensor,value")

try:
    while True:
        # Read one beam at a time, so the machine sees one change per update.
        for i in (0, 1):
            now = time.ticks_ms()
            broken = beams[i].value() == BROKEN_VALUE
            if broken != states[i] and \
                    time.ticks_diff(now, last_change[i]) > DEBOUNCE_MS:
                last_change[i] = now
                old = states[:]                 # a copy, not the same list
                states[i] = broken
                print("{},beam_{},{}".format(stamp(), NAMES[i], 0 if broken else 1))
                sm.update(old, states[:])

        led.value(0 if sm.state == Crossing.START else 1)
        time.sleep_ms(1)

except KeyboardInterrupt:
    led.value(0)
    print("")
    print("stopped - crossed A->B {}, B->A {}, peeks at A {}, at B {}".format(
        counts["crossed_ab"], counts["crossed_ba"],
        counts["peek_a"], counts["peek_b"]))
    print("Now cross slowly, back out half-way, and cross fast. Which ones did")
    print("the machine get wrong, and which state was it in when it did?")
