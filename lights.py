# Write your code here :-)
import board
import neopixel
import time
import math

pixel_pin = board.A1
num_pixels = 2

pixels = neopixel.NeoPixel(pixel_pin, num_pixels, brightness=0.25, auto_write=False)

period = 4.0
length = 2.0


RED = (255, 0, 0)
YELLOW = (255, 150, 0)
GREEN = (0, 255, 0)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
PURPLE = (100, 0, 255)
PINK = (255,0,255)

def interp(color1,color2,t):
    c1 = int(color1[0]+(color2[0]-color1[0])*t)
    c2 = int(color1[1]+(color2[1]-color1[1])*t)
    c3 = int(color1[2]+(color2[2]-color1[2])*t)
    return (c1,c2,c3)

phases = []
for i in range(num_pixels):
    phases.append(math.sin(float(i)/float(num_pixels)*2.0*3.14159/length))

print("Running")
pixels.fill((0,0,0))
pixels.show()

print(phases)
while True:
    color1 = PINK
    color2 = CYAN
    for i in range(num_pixels):
        t = (math.sin(2*3.14159/period*time.monotonic()+phases[i]))**2
        color = interp(color1,color2,t)
        pixels[i] = color
    pixels.show()
