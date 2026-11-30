from adafruit_clue import clue
import board
import displayio
from math import atan2,sqrt,sin,cos,floor,pi
from adafruit_display_shapes.circle import Circle
from adafruit_display_shapes.line import Line
from adafruit_display_shapes.triangle import Triangle
from adafruit_bitmap_font import bitmap_font
from adafruit_display_text import label


display = board.DISPLAY
clue_group = displayio.Group(max_size=4)

outer_circle = Circle(120, 120, 100, outline=clue.WHITE)
clue_group.append(outer_circle)
line_group = displayio.Group(max_size=1)
#comp_line  = Line(120,120,120,20, color=clue.RED)
comp_line = Circle(0, 0, 10, fill=clue.RED, outline=clue.RED)
line_group.append(comp_line)
#print(dir(comp_line))

clue_group.append(line_group)

display.show(clue_group)

clue.sea_level_pressure = 1020

corrections = [0,0]
mins = [-45.513, -32.242]
maxes = [30.4151, 48.8161]
def normalize(value, in_min, in_max):
    mapped = (value - in_min) * 200 / (in_max - in_min) + -100
    return max(min(mapped, 100), -100)

#clue_data = clue.simple_text_display(title="CLUE Sensor Data!", title_scale=2)

while True:
    x, y, _ = clue.magnetic
    y = y * -1
    normalized_x = normalize(x - corrections[0], mins[0], maxes[0])
    normalized_y = normalize(y - corrections[1], mins[1], maxes[1])
    #print(x,y,normalized_x,normalized_y)
    if x < mins[0]:
        mins[0] = x
        print(mins)
    if x > maxes[0]:
        maxes[0] = x
        print(maxes)
    if y < mins[1]:
        mins[1] = y
        print(mins)
    if y > maxes[1]:
        maxes[1] = y
        print(maxes)
    compass_heading = int(atan2(normalized_y, normalized_x) * 180.0 / pi)
    #clue_data[1].text = "Gyro: {:.3f} {:.3f} {:.3f}".format(*clue.gyro)
    #clue_data[2].text = "Magnetic: {:.3f} {:.3f} {:.3f}".format(*(x,y,z))
    #clue_data.show()
    t = compass_heading
    cx = 120.0+80*sin((t+270)*3.14159/180.0)
    cy = 120.0+80*cos((t+270)*3.14159/180.0)
    cx = floor(cx)
    cy = floor(cy)
    comp_line.x = cx
    comp_line.y = cy


'''
while True:
    x,y,z = clue.magnetic[0],clue.magnetic[1],clue.magnetic[2]
    t1 = (atan2(y,-x)*180/3.14159+180+90)%360
    t2 = atan2(z,x)*180/3.14159
    t3 = atan2(z,y)*180/3.14159
    clue_data[1].text = "angles: {:.3f}".format(t1)

    clue_data.show()
'''
