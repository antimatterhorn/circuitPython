# pylint: disable=bare-except

import time
import math
from digitalio import DigitalInOut, Direction, Pull
import audioio
import busio
import board
import neopixel
import adafruit_mpu6050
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
mpu = adafruit_mpu6050.MPU6050(i2c)

mpu.filter_bandwidth = 6
mpu.gyro_range = adafruit_mpu6050.GyroRange.RANGE_250_DPS

def dotwithup(vector,up):
    vmag = 0
    for i in range(len(vector)):
        vmag += vector[i]**2
    vmag = math.sqrt(vmag)
    vec = (vector[0]/vmag,vector[1]/vmag,vector[2]/vmag)
    dot = 0
    for i in range(len(vec)):
        dot += vec[i]*up[i]
    return abs(dot)

(oldx,oldy,oldz) = (0,0,0)
(x,y,z) = (0,0,0)
prevTime = time.monotonic()
curTime = time.monotonic()
oldgg = 0
gg = 0

while True:
    #print("Acceleration: X:%.2f, Y: %.2f, Z: %.2f m/s^2"%(mpu.acceleration))
    (x, y, z) = mpu.acceleration
    (gx,gy,gz) = mpu.gyro
    print(mpu.gyro)
    gyro_total = (gx/220)**2 + (gy/220)**2 + (gz/220)**2
    gg = min(gyro_total,1.0)
    up = (1,0,0)
    dot = dotwithup((x,y,z),up)
    #print((dot))
    time.sleep(0.1)