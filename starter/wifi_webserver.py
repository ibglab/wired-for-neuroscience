# wifi_webserver.py  -  ESP-2026 starter program 6 of 7
# =============================================================================
# WHAT IT DOES
#   Joins a WiFi network, prints the address it was given, and serves a small
#   web page that shows a live sensor reading and lets you switch the LED on
#   and off from a phone or laptop browser on the same network.
#
#   This is the fourth output channel, alongside the LED, the piezo and the
#   servo: the one other people can see without standing at your bench.
#
# BEFORE YOU RUN IT
#   1. Fill in SSID and PASSWORD below.
#   2. The network must be 2.4 GHz.  ESP32-S3 boards do not join 5 GHz
#      networks, and a 5 GHz-only network looks exactly like a wrong password.
#   3. Your laptop or phone must be on the SAME network as the board.  Some
#      venue and campus networks block devices from talking to each other -
#      test this before you rely on it, and have a phone hotspot as a fallback.
#
# WIFI CONFIGURATION  ->  fill these in
SSID = "your-network-name"
PASSWORD = "your-network-password"
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
LED_PIN = 5            # workshop convention: GPIO5 is always the LED
ANALOG_PIN = 8         # workshop convention: GPIO8 is the first analog input
CONNECT_TIMEOUT_S = 20
# =============================================================================

from machine import Pin, ADC
import network
import socket
import time

led = Pin(LED_PIN, Pin.OUT)
adc = ADC(Pin(ANALOG_PIN))
adc.atten(ADC.ATTN_11DB)


def connect_wifi():
    """Join the network and return the board's IP address, or None."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if wlan.isconnected():
        return wlan.ifconfig()[0]

    print("connecting to '{}' ...".format(SSID))
    wlan.connect(SSID, PASSWORD)

    deadline = time.ticks_add(time.ticks_ms(), CONNECT_TIMEOUT_S * 1000)
    while not wlan.isconnected():
        if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
            print("could not connect within {} seconds.".format(CONNECT_TIMEOUT_S))
            print("check: 2.4 GHz network? name and password exactly right?")
            return None
        time.sleep_ms(250)

    return wlan.ifconfig()[0]


def build_page(ip):
    """Return the HTML the browser will display."""
    raw = adc.read_u16()
    volts = raw * 3.3 / 65535
    state = "ON" if led.value() else "OFF"
    uptime = time.ticks_ms() // 1000

    # The page refreshes itself every 2 seconds, which is the simplest possible
    # way to get a live-looking reading without writing any JavaScript.
    return """<!DOCTYPE html>
<html>
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="2">
  <title>ESP32-S3 station</title>
  <style>
    body {{ font-family: sans-serif; margin: 2em; }}
    .value {{ font-size: 2.5em; font-weight: bold; }}
    a {{ display: inline-block; padding: 0.6em 1.2em; margin-right: 0.5em;
         border: 1px solid #444; border-radius: 6px; text-decoration: none;
         color: #000; }}
  </style>
</head>
<body>
  <h1>ESP32-S3 station</h1>
  <p>Sensor on GPIO{pin}</p>
  <p class="value">{raw}</p>
  <p>{volts:.2f} V &nbsp;|&nbsp; LED is {state} &nbsp;|&nbsp; up {uptime} s</p>
  <p><a href="/on">LED on</a><a href="/off">LED off</a></p>
  <p style="color:#666">{ip} - page refreshes every 2 seconds</p>
</body>
</html>
""".format(pin=ANALOG_PIN, raw=raw, volts=volts, state=state, uptime=uptime, ip=ip)


ip = connect_wifi()

if ip is None:
    print("not connected - nothing to serve")
else:
    print("")
    print("connected.  open this in a browser on the same network:")
    print("    http://{}/".format(ip))
    print("")

    # A socket is the software end of a network connection.  We bind one to
    # port 80 (the port browsers use by default) and wait for callers.
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 80))
    server.listen(5)

    print("serving - Ctrl-C to stop")

    try:
        while True:
            client, address = server.accept()      # waits here for a browser
            try:
                client.settimeout(5)
                request = client.recv(1024).decode()

                # The first line looks like:  GET /on HTTP/1.1
                # We only care about the path in the middle.
                first_line = request.split("\r\n")[0]
                parts = first_line.split(" ")
                path = parts[1] if len(parts) > 1 else "/"

                if path == "/on":
                    led.value(1)
                elif path == "/off":
                    led.value(0)

                body = build_page(ip)
                client.send("HTTP/1.1 200 OK\r\n")
                client.send("Content-Type: text/html\r\n")
                client.send("Connection: close\r\n\r\n")
                client.send(body)
            except Exception as e:
                print("request failed:", e)
            finally:
                client.close()                     # always, or you run out

    except KeyboardInterrupt:
        server.close()
        led.value(0)
        print("stopped - server closed")
