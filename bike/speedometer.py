from adafruit_clue import clue
import board
import displayio
from math import atan2,sqrt,sin,cos,floor
from adafruit_display_shapes.circle import Circle
#from adafruit_display_shapes.line import Line
#from adafruit_display_shapes.triangle import Triangle
from adafruit_bitmap_font import bitmap_font
from adafruit_display_text import label


display = board.DISPLAY

# Set text, font, and color
color = 0xFFFFFF
font = bitmap_font.load_font("/Cambria-Bold-48.bdf")

text = "00"
# Create the tet label
text_area = label.Label(font, text=text, color=color, scale=3)

# Set the location
text_area.anchor_point = (0.5, 0.5)
text_area.anchored_position = (display.width // 2, display.height // 2)

display.show(text_area)

while True:
    x,y,z = clue.gyro[0],clue.gyro[1],clue.gyro[2]
    t = (atan2(y,-x)*180/3.14159+180+90)%360
    text = str(floor(t*0.1))

    # this below isn't strictly necessary as i can just change text_area.text and be done
    # but i found that a complete redraw looks nicer on screen
    text_area = label.Label(font, text=text, color=color, scale=3)

    # Set the location
    text_area.anchor_point = (0.5, 0.5)
    text_area.anchored_position = (display.width // 2, display.height // 2)

    display.show(text_area)

