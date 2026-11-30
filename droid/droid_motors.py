from adafruit_servokit import ServoKit
import time
import math


timeSince = 0
# Set channels to the number of servo channels on your kit.
# 8 for FeatherWing, 16 for Shield/HAT/Bonnet.
kit = ServoKit(channels=8)

head  = kit.servo[0]
leftLeg = kit.continuous_servo[4]
rightLeg = kit.continuous_servo[3]

lookspeed = 30

def initialize():
    head.angle = 85
    leftLeg.throttle = -0.5
    rightLeg.throttle = 0.5
    time.sleep(0.1)
    head.angle = 90
    stall()

def stall():
    leftLeg.throttle = 0
    rightLeg.throttle = 0

def turnLeft():
    leftLeg.throttle = -0.25
    rightLeg.throttle = -0.25

def turnRight():
    rightLeg.throttle = 0.25
    leftLeg.throttle = 0.25

def forward():
    leftLeg.throttle = 0.5
    rightLeg.throttle = -0.5

def backward():
    leftLeg.throttle = -0.5
    rightLeg.throttle = 0.5

def sign(x):
    if x >= 0:
        return 1
    else:
        return -1

def lookat(angle,speed):
    curAngle = head.angle
    if abs(angle-curAngle)>speed:
        head.angle += speed*sign(angle-curAngle)
    else:
        head.angle = angle

def look(angle):
    head.angle = angle

def lookLeft():
    head.angle = max(0,head.angle-lookspeed)

def lookRight():
    head.angle = min(180,head.angle+lookspeed)

initialize()
stall()
time.sleep(0.1)
turnRight()
time.sleep(0.1)
forward()
time.sleep(0.1)
stall()

'''
kit.servo[0].angle = 180
kit.continuous_servo[1].throttle = 1
time.sleep(1)
#kit.continuous_servo[2].throttle = -1
time.sleep(1)
kit.servo[0].angle = 90
kit.continuous_servo[1].throttle = 0
#kit.continuous_servo[2].throttle = 0
'''
