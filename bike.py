from adafruit_clue import clue
import board
import displayio
from math import atan2,sqrt,sin,cos,floor,pi
from adafruit_bitmap_font import bitmap_font
from adafruit_display_text import label
import time

display = board.DISPLAY

# Set text, font, and color
color = 0xFFFFFF
speedFont = bitmap_font.load_font("/Cambria-Bold-48.bdf")
homeFont = bitmap_font.load_font("/Helvetica-Bold-16.bdf")

# set mode 0 defaults
maxSpeed = 0
speedMode = 0

# set mode 1 defaults
clue.sea_level_pressure = 1015
initial_height = clue.altitude
clue_display = clue.simple_text_display(
            text_scale=1,
            #colors=(clue.CYAN, clue.CYAN, clue.RED, clue.RED, 0, clue.YELLOW, clue.PURPLE, clue.GREEN, clue.WHITE),
            font=homeFont,
        )
corrections = [0,0]
mins = [-2.45455, 2.81818]
maxes = [-1.72727, 3.54545]
def normalize(value, in_min, in_max):
    mapped = (value - in_min) * 200 / (in_max - in_min) + -100
    return max(min(mapped, 100), -100)

# set mode 2 defaults
def convertTime(value):
    return "{:0>2d}:{:0>2d}:{:0>2d}".format(floor(value/3600),floor(value/60),floor(value%60))
time_display = clue.simple_text_display(
            text_scale=1,
            #colors=(clue.CYAN, clue.CYAN, clue.RED, clue.RED, 0, clue.YELLOW, clue.PURPLE, clue.GREEN, clue.WHITE),
            font=speedFont,
        )
startTime = time.monotonic()
savedTime = 0
thisTime = 0
nowtext = convertTime(thisTime)
savetext = convertTime(savedTime)
nowLabel = label.Label(speedFont, text=nowtext, color=clue.WHITE, scale=1)
saveLabel = label.Label(speedFont, text=savetext, color=clue.CYAN, scale=1)

# Set the location
nowLabel.anchor_point = saveLabel.anchor_point = (0.5, 0.5)
nowLabel.anchored_position = (display.width // 2, display.height // 2)
saveLabel.anchored_position = (display.width // 2, display.height // 4)
timeLabels = displayio.Group(max_size=2)
timeLabels.append(nowLabel)
timeLabels.append(saveLabel)


mode = 2

while True:
    if clue.button_b:
        time.sleep(0.5)
        mode = (mode+1)%3
        print(mode)
    if clue.touch_0:
        mode = 0
    if clue.touch_1:
        mode = 1
    if clue.touch_2:
        mode = 2
    if mode==0:
        if clue.button_a:
            time.sleep(0.2)
            speedMode = (speedMode+1)%2
            clue.pixel.fill(clue.RED)
        else:
            clue.pixel.fill(0)
        x,y,z = clue.gyro[0],clue.gyro[1],clue.gyro[2]
        t = (atan2(y,-x)*180/3.14159+180+90)%360
        speed = t*0.1
        maxSpeed = max(maxSpeed,speed)
        if speedMode == 0:
            text = "{:.1F}".format(speed)
            color = 0xFFFFFF
        else:
            text = "{:.1F}".format(maxSpeed)
            color = clue.CYAN

        # this below isn't strictly necessary as i can just change text_area.text and be done
        # but i found that a complete redraw looks nicer on screen
        text_area = label.Label(speedFont, text=text, color=color, scale=2)

        # Set the location
        text_area.anchor_point = (0.5, 0.5)
        text_area.anchored_position = (display.width // 2, display.height // 2)

        display.show(text_area)
    elif mode==1:

        clue_display[1].text = "Environment"
        clue_display[2].text = "Press A to reset initial height!"

        if clue.button_a:
            initial_height = clue.altitude
            clue.pixel.fill(clue.RED)
        else:
            clue.pixel.fill(0)
        clue_display[5].text = "Altitude: {:.1f} ft".format(clue.altitude*3.28084)
        clue_display[6].text = "Climb: {:.1f} ft".format((clue.altitude - initial_height)*3.28084)
        clue_display[7].text = "Temperature: {:.1f}F".format(clue.temperature*9.0/5.0+32.0)
        clue_display[8].text = "Humidity: {:.1f}%".format(clue.humidity)

        x, y, _ = clue.magnetic
        y = y * -1
        normalized_x = normalize(x - corrections[0], mins[0], maxes[0])
        normalized_y = normalize(y - corrections[1], mins[1], maxes[1])

        compass_heading = int(atan2(normalized_y, normalized_x) * 180.0 / pi)
        # compass_heading is between -180 and +180 since atan2 returns -pi to +pi
        # this translates it to be between 0 and 360
        compass_heading += 180
        clue_display[9].text = "Heading: {:.1f}".format(compass_heading)


        clue_display.show()
    elif mode==2:
        thisTime = time.monotonic() - startTime
        if clue.button_a:
            savedTime = thisTime
            startTime = time.monotonic()
            clue.pixel.fill(clue.RED)
            time.sleep(0.5)
        else:
            clue.pixel.fill(0)
        nowtext = convertTime(thisTime)
        savetext = convertTime(savedTime)

        nowLabel.text = nowtext
        saveLabel.text = savetext

        display.show(timeLabels)

