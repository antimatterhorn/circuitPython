# pylint: disable=bare-except

import time
import math
from digitalio import DigitalInOut, Direction, Pull
import audioio
import busio
import board
import neopixel
import adafruit_lis3dh
import gc


POWER_PIN = board.D10
SWITCH_PIN = board.D9
switch = DigitalInOut(SWITCH_PIN)
switch.direction = Direction.INPUT
switch.pull = Pull.UP
enable = DigitalInOut(POWER_PIN)
enable.direction = Direction.OUTPUT
enable.value = True


# Set up accelerometer on I2C bus, 4G range:
i2c = busio.I2C(board.SCL, board.SDA)
accel = adafruit_lis3dh.LIS3DH_I2C(i2c)
accel.range = adafruit_lis3dh.RANGE_4_G


while True:
    time.sleep(0.05)                     # so as not to overload the proc
    x, y, z = accel.acceleration # Read accelerometer
    accel_total = x * x + z * z
    print((x,y,z))