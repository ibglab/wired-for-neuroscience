# d3-02-mpu6050.py  -  Day 3, 11:00-11:45  ·  MPU6050 build (after D3S3)
# =============================================================================
# WHAT IT DOES
#   Reads acceleration and rotation from an MPU6050 over I2C, prints a stable
#   subset first, then classifies the board's posture: flat, tilted left,
#   tilted right, nose up, nose down, or moving.
#
#   Run i2c_scan.py first (D3S3) - it gives you this module's address.
#
# WHAT AN IMU ACTUALLY MEASURES
#   The accelerometer measures every force on the chip, and gravity is one.
#   Sitting still it reads about 1 g straight down, and which axis that lands
#   on tells you how the board is tilted. Shake it and gravity gets buried in
#   the shaking — which is why "is it moving?" and "which way up is it?" are
#   two different questions and this program answers them separately.
#
#   The gyroscope measures rate of turn, in degrees per second. It reads zero
#   when still no matter how the board is oriented, and it drifts if you
#   integrate it. Use it for "is it turning", not for "which way is it facing".
#
# WIRING - the same four wires as the scan
#   VCC --- 3.3 V     GND --- GND     SDA --- GPIO11     SCL --- GPIO12
#
# PIN CONFIGURATION
SDA_PIN = 11
SCL_PIN = 12
MPU_ADDR = 0x68        # 0x69 if the module's AD0 pin is pulled high
PERIOD_MS = 200
MOVING_THRESHOLD_G = 0.25    # how far from 1 g total counts as "moving"
TILT_THRESHOLD_G = 0.35      # how much sideways gravity counts as "tilted"
# =============================================================================

from machine import Pin, I2C
import time

i2c = I2C(0, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=400000)

# Register 0x6B is the power-management register. The MPU6050 wakes up asleep,
# so writing 0 here is the one piece of setup it cannot do without.
i2c.writeto_mem(MPU_ADDR, 0x6B, b"\x00")
time.sleep_ms(100)


def read_word(reg):
    """Two bytes, big-endian, as a signed number."""
    hi, lo = i2c.readfrom_mem(MPU_ADDR, reg, 2)
    value = (hi << 8) | lo
    return value - 65536 if value > 32767 else value


def read_all():
    """Returns acceleration in g and rotation in degrees per second."""
    ax = read_word(0x3B) / 16384.0      # default range is +/-2 g
    ay = read_word(0x3D) / 16384.0
    az = read_word(0x3F) / 16384.0
    gx = read_word(0x43) / 131.0        # default range is +/-250 deg/s
    gy = read_word(0x45) / 131.0
    gz = read_word(0x47) / 131.0
    return ax, ay, az, gx, gy, gz


def classify(ax, ay, az):
    """Turn three numbers into one word a human can check against reality."""
    magnitude = (ax * ax + ay * ay + az * az) ** 0.5

    # Total force well away from 1 g means something other than gravity is
    # acting: the board is being moved. Orientation is meaningless right now.
    if abs(magnitude - 1.0) > MOVING_THRESHOLD_G:
        return "moving"

    if ax > TILT_THRESHOLD_G:
        return "nose down"
    if ax < -TILT_THRESHOLD_G:
        return "nose up"
    if ay > TILT_THRESHOLD_G:
        return "tilt right"
    if ay < -TILT_THRESHOLD_G:
        return "tilt left"
    if az < -TILT_THRESHOLD_G:
        return "upside down"
    return "flat"


print("MPU6050 at 0x{:02X}. Tilt and shake the board. Ctrl-C to stop."
      .format(MPU_ADDR))
print("")
print("ax_g    ay_g    az_g    |a|     gx      gy      gz      state")

start = time.ticks_ms()

try:
    while True:
        ax, ay, az, gx, gy, gz = read_all()
        mag = (ax * ax + ay * ay + az * az) ** 0.5
        state = classify(ax, ay, az)

        print("{:+.2f}   {:+.2f}   {:+.2f}   {:.2f}    "
              "{:+6.1f}  {:+6.1f}  {:+6.1f}   {}"
              .format(ax, ay, az, mag, gx, gy, gz, state))

        time.sleep_ms(PERIOD_MS)

except KeyboardInterrupt:
    print("")
    print("stopped")
    print("Check the classifier against what you actually did: hold the board")
    print("in each posture for five seconds and see whether the word matches.")
    print("A classifier tuned on one person's hand rarely survives a second.")
