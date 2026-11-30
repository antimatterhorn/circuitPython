# pylint: disable=bare-except

import time
import math
from digitalio import DigitalInOut, Direction, Pull
import audioio
import audiocore
import audiomixer
import busio
import board
import neopixel
import adafruit_lis3dh
import gc
import math

audio = audioio.AudioOut(board.A0)

POWER_PIN = board.D10
SWITCH_PIN = board.D9
switch = DigitalInOut(SWITCH_PIN)
switch.direction = Direction.INPUT
switch.pull = Pull.UP
enable = DigitalInOut(POWER_PIN)
enable.direction = Direction.OUTPUT
enable.value = True
mode = 0

start_time = time.monotonic()

idle_file = open('sounds/' + 'idle' + '.wav', 'rb')
swing_file = open('sounds/' + 'swingloop' + '.wav', 'rb')
idle = audiocore.WaveFile(idle_file)
swing = audiocore.WaveFile(swing_file)
mixer = audiomixer.Mixer(voice_count=2,channel_count=1,sample_rate=22050)
audio.play(mixer)
mixer.play(idle,voice=0,loop=True)
mixer.play(swing,voice=1,loop=True)
while mixer.playing:
    t = time.monotonic()-start_time
    l = 0.5*(math.sin(2*3.14159/20*t)+1.0)
    mixer.voice[1].level = l
    mixer.voice[0].level = 1-l
    time.sleep(1)
    print((l,1-l))

