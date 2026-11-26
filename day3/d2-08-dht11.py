# d2-08-dht11.py  -  Day 3, 09:10-10:00 (D3S2)  ·  Digital sensors: environment, every pair, first
# =============================================================================
# WHAT IT DOES
#   Reads a DHT11 temperature/humidity module once every two seconds, logs it
#   in the usual CSV format, and then builds the repeatability table this
#   session asks for: ten readings of the same unchanged room, so you can see
#   how much the number moves when the world does not.
#
# WHAT THIS SENSOR IS AND IS NOT
#   A DHT11 is a teaching sensor. Its own datasheet claims +/-2 degrees C and
#   +/-5% relative humidity, and it reports whole numbers only. It is perfect
#   for showing that an enclosure warms up; it cannot support a claim about a
#   1 degree difference between two cages. Say which of those you are doing.
#
# WIRING
#   DHT11 module: VCC --- 3.3 V,  GND --- GND,  DATA --- GPIO13
#   Bare (non-module) sensors need a 10k pull-up from DATA to 3.3 V; the
#   three-pin modules already have one on board.
#
# PIN CONFIGURATION
DHT_PIN = 13
PERIOD_S = 2           # a DHT11 cannot be read faster than about once a second
TABLE_SAMPLES = 10
# =============================================================================

from machine import Pin
import dht
import time

sensor = dht.DHT11(Pin(DHT_PIN))

print("DHT11 on GPIO{} - first {} readings become the repeatability table."
      .format(DHT_PIN, TABLE_SAMPLES))
print("Leave it completely alone while they are collected.")
print("")
print("timestamp_ms,sensor,value")

start = time.ticks_ms()
temps = []
hums = []
n = 0

try:
    while True:
        try:
            sensor.measure()
            t = sensor.temperature()
            h = sensor.humidity()
        except OSError as e:
            # A failed read is normal now and then: the DHT11's one-wire
            # protocol is timing-sensitive. Report it, do not hide it.
            print("{},dht_error,1   # {}".format(
                time.ticks_diff(time.ticks_ms(), start), e))
            time.sleep(PERIOD_S)
            continue

        ms = time.ticks_diff(time.ticks_ms(), start)
        print("{},temp_c,{}".format(ms, t))
        print("{},humidity_pct,{}".format(ms, h))

        if n < TABLE_SAMPLES:
            temps.append(t)
            hums.append(h)
            n += 1
            if n == TABLE_SAMPLES:
                print("")
                print("--- repeatability table, {} readings, nothing changed ---"
                      .format(TABLE_SAMPLES))
                print("temperature: {} to {} C   spread {} C"
                      .format(min(temps), max(temps), max(temps) - min(temps)))
                print("humidity:    {} to {} %   spread {} %"
                      .format(min(hums), max(hums), max(hums) - min(hums)))
                print("")
                print("That spread is the smallest change this sensor could")
                print("ever detect. Any effect smaller than it is invisible.")
                print("")

        time.sleep(PERIOD_S)

except KeyboardInterrupt:
    print("stopped")
