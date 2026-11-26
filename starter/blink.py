# blink.py  -  ESP-2026 starter program 1 of 7
# =============================================================================
# WHAT IT DOES
#   Turns an LED on and off once per second, forever.
#   Stop it with Ctrl-C in the REPL, or the MicroPico stop button.
#
# WIRING
#   GPIO5 ---[ 220 ohm resistor ]--- long leg of LED (+)
#                                    short leg of LED (-) --- GND
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
LED_PIN = 5            # workshop convention: GPIO5 is always the LED
ON_SECONDS = 0.5       # how long the LED stays lit
OFF_SECONDS = 0.5      # how long it stays dark
# =============================================================================

from machine import Pin
import time

# Pin(n, Pin.OUT) claims GPIO n and makes it an OUTPUT: the ESP32 now drives
# this pin to 3.3 V or 0 V instead of listening to it.
led = Pin(LED_PIN, Pin.OUT)

print("Blinking on GPIO{}.  Ctrl-C to stop.".format(LED_PIN))

try:
    while True:
        led.value(1)              # 1 = 3.3 V on the pin = current flows = lit
        print("on")
        time.sleep(ON_SECONDS)

        led.value(0)              # 0 = 0 V on the pin = no current = dark
        print("off")
        time.sleep(OFF_SECONDS)

except KeyboardInterrupt:
    # Without this the LED would be left in whatever state it was in when you
    # stopped the program. Always leave the hardware in a known state.
    led.value(0)
    print("stopped - LED off")
