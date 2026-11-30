from adafruit_clue import clue
import board
from math import sin
import time

def get_tone(x):
    if x > 0:
        return x*2000+800
    elif x < 0:
        return x*2000+700

last = 0
i = 0
freq = 10
while True:
    i += 1
    val = sin(i/freq)
    d = val - last
    tone = get_tone(d)
    #print(tone)
    clue.start_tone(tone)
    time.sleep(0.1)
    last = val
    clue.stop_tone()
    #print(val)