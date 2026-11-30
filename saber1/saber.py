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
import adafruit_mpu6050
import gc
import random

audio = audioio.AudioOut(board.A0)
mode = 0

NUM_PIXELS = 144
NEOPIXEL_PIN = board.D5
POWER_PIN = board.D10
SWITCH_PIN = board.D9
switch = DigitalInOut(SWITCH_PIN)
switch.direction = Direction.INPUT
switch.pull = Pull.UP
enable = DigitalInOut(POWER_PIN)
enable.direction = Direction.OUTPUT
enable.value = False

color_switch = DigitalInOut(board.D12)
color_switch.direction = Direction.INPUT
color_switch.pull = Pull.UP

# colors
cyan = (0, 100, 255)
blue = (0,0,255)
farmhand = (0,255,255)
kylo = (255,15,0)
vader = (255,0,0)
orange = (255,60,0)
yellow = (255,120,0)
white = (255,255,255)
green = (0,255,0)
rotj = (40,255,0)
magenta = (255,0,255)
purple = (100,0,255)
lavender = (214,100,255)

colors = [rotj,green,
            cyan,blue,farmhand,
            kylo,vader,orange,
            yellow,white,
            magenta,purple,lavender]

COLOR = 0
COLOR_SWING = colors[COLOR]
COLOR_HIT = (255, 255, 255)  # "hit" color is white

strip = neopixel.NeoPixel(NEOPIXEL_PIN, NUM_PIXELS,
    brightness=1, auto_write=False)
strip.fill(0)                          # NeoPixels off ASAP on startup
strip.show()

# Set up accelerometer on I2C bus, 4G range:
i2c = busio.I2C(board.SCL, board.SDA)
mpu = adafruit_mpu6050.MPU6050(i2c)
mpu.filter_bandwidth = 6
mpu.gyro_range = adafruit_mpu6050.GyroRange.RANGE_250_DPS

# sensitivity
HIT_THRESHOLD = 1100
hit = False
hit_time = 3
SWING_THRESHOLD = 50
flicker_rate = 0.1

time_out = int(flicker_rate *0.5)

#gc.enable()

def play_wav(name, loop=False, rate=None):
    #print("playing", name)
    try:
        wave_file = open('sounds/' + name + '.wav', 'rb')
        wave = audioio.WaveFile(wave_file)
        if rate is not None:
            wave.sample_rate = rate
        audio.play(wave, loop=loop)
    except:
        return

def mix(color_1, color_2, weight_2):
    if weight_2 < 0.0:
        weight_2 = 0.0
    elif weight_2 > 1.0:
        weight_2 = 1.0
    weight_1 = 1.0 - weight_2
    return (int(color_1[0] * weight_1 + color_2[0] * weight_2),
            int(color_1[1] * weight_1 + color_2[1] * weight_2),
            int(color_1[2] * weight_1 + color_2[2] * weight_2))

def dim(col,byamt):
    amt = 1-byamt
    cold = (int(col[0]*amt),int(col[1]*amt),int(col[2]*amt))
    return (cold)

def power(sound, duration, reverse):
    if reverse:
        prev = NUM_PIXELS
    else:
        prev = 0
    gc.collect()                   # Tidy up RAM now so animation's smoother
    start_time = time.monotonic()  # Save audio start time
    play_wav(sound)
    while True:
        elapsed = time.monotonic() - start_time  # Time spent playing sound
        if elapsed > duration:                   # Past sound duration?
            break                                # Stop animating
        fraction = elapsed / duration            # Animation time, 0.0 to 1.0
        if reverse:
            fraction = 1.0 - fraction            # 1.0 to 0.0 if reverse
        fraction = math.pow(fraction, 0.5)       # Apply nonlinear curve
        threshold = int(NUM_PIXELS * fraction + 0.5)
        num = threshold - prev # Number of pixels to light on this pass
        if num != 0:
            if reverse:
                strip[threshold:prev] = [0] * -num
            else:
                strip[prev:threshold] = [colors[COLOR]] * num
            strip.show()
            # NeoPixel writes throw off time.monotonic() ever so slightly
            # because interrupts are disabled during the transfer.
            # We can compensate somewhat by adjusting the start time
            # back by 30 microseconds per pixel.
            start_time -= NUM_PIXELS * 0.00003
            prev = threshold

    if reverse:
        strip.fill(0)                            # At end, ensure strip is off
    else:
        strip.fill(colors[COLOR])                   # or all pixels set on
    strip.show()
    while audio.playing:                         # Wait until audio done
        pass

def dotwithup(vector,up):
    vmag = 0
    for i in range(len(vector)):
        vmag += vector[i]**2
    vmag = math.sqrt(vmag)
    vec = (vector[0]/vmag,vector[1]/vmag,vector[2]/vmag)
    dot = 0
    for i in range(len(vec)):
        dot += vec[i]*up[i]
    return max(dot,0)

while True:
    gc.collect()
    #print(gc.mem_free())
    if not switch.value:                    # button pressed?
        if mode == 0:                       # If currently off...
            enable.value = True
            power('on', 0.5, False)         # Power up!
            mode = 1                        # ON (idle) mode now
        else:                               # else is currently on...
            mode = 0                        # OFF mode now
            power('off', 0.7, True)        # Power down
            enable.value = False
        while not switch.value:             # Wait for button release
            time.sleep(0.2)                 # to avoid repeated triggering
    elif mode >= 1:                         # If not OFF mode...
        #time.sleep(0.2)                     # so as not to overload the proc

        idle_file = open('sounds/' + 'idle' + '.wav', 'rb')
        swinglow_file = open('sounds/' + 'swinglooplow' + '.wav', 'rb')
        swinghigh_file = open('sounds/' + 'swingloophigh' + '.wav', 'rb')
        idle = audiocore.WaveFile(idle_file)
        swinglow = audiocore.WaveFile(swinglow_file)
        swinghigh = audiocore.WaveFile(swinghigh_file)
        voices = [idle,swinghigh,swinglow]
        vc = 2  # set to 3 when memory and volume issues resolved
        mixer = audiomixer.Mixer(voice_count=vc,channel_count=1,sample_rate=22050)
        audio.play(mixer)
        time_started = time.monotonic()
        flicker_time = 0
        for i in range(vc):
            mixer.play(voices[i],voice=i,loop=True)
        while mixer.playing:
            now = time.monotonic()
            '''
            if (now-time_started) % flicker_rate == 0:
                strip.fill(dim(COLOR_IDLE,0.90))
                strip.show()
                flicker_time = now
                print("flickerd %d",now)
            if (now-flicker_time) > time_out:
                strip.fill(COLOR_IDLE)
                strip.show()
            '''
            if not color_switch.value:
                COLOR += 1
                if COLOR > len(colors)-1:
                    COLOR = 0
                strip.fill(colors[COLOR])
                strip.show()
                time.sleep(1.0)


            gc.collect()
            #print(gc.mem_free())
            (x, y, z) = mpu.acceleration        # Read accelerometer
            (gx,gy,gz) = mpu.gyro

            accel_total = x * x + y*y + z * z
            #gyro_total = (gx/220)**2 + (gy/220)**2 + (gz/220)**2
            gyro_total = (gy/220)**2 + (gz/220)**2  # I think i don't want wrist twists
            gg = min(gyro_total,1.0)

            up = (1,0,0)
            dot = dotwithup((x,y,z),up) if vc==3 else 1.0

            #mixer.voice[2].level = gg*(1-dot)
            mixer.voice[1].level = gg*dot
            mixer.voice[0].level = 1-gg
            #print(gc.mem_free())
            if accel_total > HIT_THRESHOLD:
                #print("triggered")
                TRIGGER_TIME = time.monotonic() # Save initial time of hit
                for i in range(vc):
                    mixer.stop_voice(i)
                hitno = random.randint(1,3)
                hit_file = open('sounds/' + 'hit' + str(hitno)+ '.wav', 'rb')
                wave = audioio.WaveFile(hit_file)
                audio.play(wave, loop=False)                 # Start playing 'hit' sound
                COLOR_ACTIVE = COLOR_HIT        # Set color to fade from
                mode = 3                        # HIT mode
                while audio.playing:               # And sound currently playing...
                    blend = time.monotonic() - TRIGGER_TIME # Time since triggered
                    strip.fill(mix(COLOR_ACTIVE, colors[COLOR], blend))
                    strip.show()
                strip.fill(colors[COLOR])
                strip.show()
                mode = 1
            if not switch.value:
                mode = 0                        # OFF mode now
                power('off', 0.7, True)        # Power down
                enable.value = False
                for i in range(vc):
                    mixer.stop_voice(i)
                while not switch.value:             # Wait for button release
                    time.sleep(0.2)                 # to avoid repeated triggering