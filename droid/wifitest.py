import board,busio
from secrets import secrets

'''
#-----------------------
# DISPLAY STUFF
#-----------------------
import displayio
from adafruit_display_text import label
import adafruit_ssd1327

i2c = busio.I2C(board.SCL, board.SDA)
display_bus = displayio.I2CDisplay(i2c, device_address=0x3D)
display = adafruit_ssd1327.SSD1327(display_bus, width=128, height=128)

# Make the display context
splash = displayio.Group()
display.show(splash)

WIDTH = 128
HEIGHT = 128
BORDER = 8
FONTSCALE = 1

# Draw a background rectangle, but not the full display size
color_bitmap = displayio.Bitmap(
    display.width - BORDER * 2, display.height - BORDER * 2, 1
)
color_palette = displayio.Palette(1)
color_palette[0] = 0xFFFFFF  # White
bg_sprite = displayio.TileGrid(
    color_bitmap, pixel_shader=color_palette, x=BORDER, y=BORDER
)
splash.append(bg_sprite)

# Draw a smaller inner rectangle
inner_bitmap = displayio.Bitmap(
    display.width - BORDER * 4, display.height - BORDER * 4, 1
)
inner_palette = displayio.Palette(1)
inner_palette[0] = 0x888888  # Gray
inner_sprite = displayio.TileGrid(
    inner_bitmap, pixel_shader=inner_palette, x=BORDER * 2, y=BORDER * 2
)
splash.append(inner_sprite)

# Draw a label
text = "Hello World!"
text_area = label.Label(terminalio.FONT, text=text, color=0xFFFFFF)
text_width = text_area.bounding_box[2] * FONTSCALE
text_group = displayio.Group(
    scale=FONTSCALE,
    x=display.width // 2 - text_width // 2,
    y=display.height // 2,
)
text_group.append(text_area)  # Subgroup for text scaling
splash.append(text_group)
'''
#-----------------------
# WIFI STUFF
#-----------------------
import ipaddress
import wifi
import socketpool
import ssl
import adafruit_requests
import time

ssid=secrets.ssid
passwd=secrets.password

for network in wifi.radio.start_scanning_networks():
    print(network, network.ssid, network.channel)
wifi.radio.stop_scanning_networks()

print("joining network...")
print(wifi.radio.connect(ssid=ssid,password=passwd))
# the above gives "ConnectionError: Unknown failure" if ssid/passwd is wrong

print("my IP addr:", wifi.radio.ipv4_address)

print("pinging 1.1.1.1...")
ip1 = ipaddress.ip_address("1.1.1.1")
print("ip1:",ip1)
print("ping:", wifi.radio.ping(ip1))


pool = socketpool.SocketPool(wifi.radio)
request = adafruit_requests.Session(pool, ssl.create_default_context())

print("Fetching wifitest.adafruit.com...");
response = request.get("http://wifitest.adafruit.com/testwifi/index.html")
print(response.status_code)
print(response.text)

print("Fetching https://httpbin.org/get...");
response = request.get("https://httpbin.org/get")
print(response.status_code)
print(response.json())

#-----------------------
# LED STUFF
#-----------------------
import neopixel
leds = neopixel.NeoPixel( board.NEOPIXEL, 16, brightness=0.05)

color_time = 1.0  # seconds between colors
color_step = 20  # steps between each color
# the colors I want to fade between
my_colors = (
    (255,0,255),
    (0,255,255),
    (255,0,0),
    (0,255,0),
    (0,0,255),
    (0,0,0),
)

# fade between two color tuples, colorA and colorB
# t goes between 0 and 1, 0=colorA, 1=colorB
def color_fade(colorA, colorB, t):
    def lerp(begin,end,t): # func-in-a-func! "lerp" = "linear interpolation"
        return begin + t*(end-begin)
    (r1,g1,b1) = colorA
    (r2,g2,b2) = colorB
    return (lerp(r1,r2,t), lerp(g1,g2,t), lerp(b1,b2,t))

# let's fade through all our colors
color = my_colors[ 0 ]
color_next = my_colors[ 1 ]
color_index = 0
fade_amount = 0 # fade amount, goes 0 to 1.0
while True:
    #print("fade_amount: %1.2f" % fade_amount, "color:%d,%d,%d" % color )
    leds.fill(color)
    color = color_fade(color, color_next, fade_amount ) # fade color
    fade_amount = fade_amount + (color_time/color_step)
    if fade_amount >= 1.0:  # we've fully faded to new color
        #print("next color!")
        fade_amount = 0  # reset our fade_amount
        color_index = (color_index+1) % len(my_colors) # go to next color
        color = color_next # move new color to current color
        color_next = my_colors[ color_index ]
    time.sleep(color_time/color_step)
