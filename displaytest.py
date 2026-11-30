import busio
import board
import displayio
import adafruit_ssd1327
import terminalio
from adafruit_display_text import label
from math import atan2,sqrt,sin,cos,floor,pi
from adafruit_bitmap_font import bitmap_font
import time

displayio.release_displays()

i2c         = busio.I2C(board.SCL1, board.SDA1)
display_bus = displayio.I2CDisplay(i2c,device_address=0x3D)
display     = adafruit_ssd1327.SSD1327(display_bus, width=128, height=128)

# Set text, font, and color
color = 0xFFFFFF
speedFont = bitmap_font.load_font("/Cambria-Bold-48.bdf")
homeFont = bitmap_font.load_font("/Helvetica-Bold-16.bdf")



def convertTime(value):
    return "{:0>2d}:{:0>2d}:{:0>2d}".format(floor(value/3600),floor(value/60),floor(value%60))



startTime = time.monotonic()
thisTime = 0
nowtext = convertTime(thisTime)
nowLabel = label.Label(homeFont, text=nowtext, scale=1)
nowLabel.anchor_point = (0.5, 0.5)
nowLabel.anchored_position = (display.width // 2, display.height // 2)

timeLabels = displayio.Group(max_size=2)
timeLabels.append(nowLabel)

while True:
    thisTime = time.monotonic() - startTime
    nowtext = convertTime(thisTime)
    nowLabel.text = nowtext

    display.show(timeLabels)
