# i2c_scan.py  -  ESP-2026 starter program 4 of 7
# =============================================================================
# WHAT IT DOES
#   Asks every possible address on the I2C bus whether anything is there, and
#   prints what answers.  This is the first thing to run whenever an I2C sensor
#   "doesn't work" - it separates a wiring problem from a code problem in about
#   five seconds.
#
#   Found your sensor's address?  The wiring is good; the fault is in the code.
#   Found nothing?  Do not touch the code yet - it is the wiring, the power, or
#   the pull-up resistors.
#
# WIRING - two shared wires, however many sensors you have
#   GPIO11 --- SDA (data)
#   GPIO12 --- SCL (clock)
#   3.3 V  --- VCC          GND --- GND
#
#   I2C needs pull-up resistors on both lines.  Breakout boards like the
#   GY-521/MPU6050 have them built in, so you usually do not add your own.
#
# PIN CONFIGURATION  ->  change these if your board is wired differently
SDA_PIN = 11           # workshop convention: GPIO11 is SDA
SCL_PIN = 12           # workshop convention: GPIO12 is SCL
I2C_FREQ = 100000      # 100 kHz - the slow, forgiving standard speed
# =============================================================================

from machine import Pin, I2C
import time

# Addresses you are likely to meet in this workshop.  An address is not a
# guarantee of identity - several different chips share addresses - so treat
# these as hints, not proof.
KNOWN = {
    0x0D: "HMC5883L / QMC5883L magnetometer",
    0x1E: "HMC5883L magnetometer",
    0x23: "BH1750 light sensor",
    0x27: "PCF8574 LCD backpack",
    0x39: "TSL2561 light sensor",
    0x3C: "SSD1306 OLED display",
    0x3D: "SSD1306 OLED display (alternate)",
    0x40: "INA219 current sensor / HTU21 humidity",
    0x44: "SHT3x / SHT4x temperature-humidity",
    0x48: "ADS1115 external ADC",
    0x50: "AT24C EEPROM",
    0x53: "ADXL345 accelerometer",
    0x57: "AT24C32 EEPROM (on DS3231 modules)",
    0x68: "MPU6050 / MPU9250 IMU, or DS3231/DS1307 clock",
    0x69: "MPU6050 IMU (AD0 pulled high)",
    0x76: "BME280 / BMP280 pressure",
    0x77: "BME280 / BMP280 pressure (alternate)",
}

i2c = I2C(0, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN), freq=I2C_FREQ)

print("Scanning I2C on SDA=GPIO{}, SCL=GPIO{} ...".format(SDA_PIN, SCL_PIN))
time.sleep_ms(100)

found = i2c.scan()

if not found:
    print("")
    print("Nothing answered.  Work through these in order:")
    print("  1. Is the sensor powered?  Measure 3.3 V across its VCC and GND.")
    print("  2. Are SDA and SCL swapped?  Try exchanging the two wires.")
    print("  3. Are all four wires actually in the rows you think they are?")
    print("  4. Does the module have pull-up resistors?  Most breakouts do.")
    print("  5. Only then suspect the sensor itself - swap in a known-good one.")
else:
    print("")
    print("{} device(s) answered:".format(len(found)))
    for addr in found:
        name = KNOWN.get(addr, "unknown device - check the module's datasheet")
        print("  0x{:02X}  (decimal {:>3})   {}".format(addr, addr, name))
    print("")
    print("Use the address above in your sensor code, e.g. 0x{:02X}.".format(found[0]))
