from secrets import secrets
import ipaddress
import wifi
import socketpool
import ssl
import adafruit_requests
import neopixel
import board

# import Adafruit IO REST client.
from adafruit_io.adafruit_io import IO_HTTP, AdafruitIO_RequestError
import adafruit_esp32spi.adafruit_esp32spi_socket as socket

# Set your Adafruit IO Username and Key in secrets.py
# (visit io.adafruit.com if you need to create an account,
# or if you need your Adafruit IO key.)
aio_username = secrets["aio_username"]
aio_key = secrets["aio_key"]

leds = neopixel.NeoPixel( board.NEOPIXEL, 16, brightness=0.05)

HEAD_POS_FEED = "bt1droidhead"
COLOR_FEED = "bt1droid-dot-color"
CURRENT_COLOR = 0xFFFFFF
CURRENT_POS = 0

lastColor = CURRENT_COLOR
lastPos = CURRENT_POS

#-----------------------
# WIFI STUFF
#-----------------------
ssid=secrets["ssid"]
passwd=secrets["password"]

for network in wifi.radio.start_scanning_networks():
    print(network, network.ssid, network.channel)
wifi.radio.stop_scanning_networks()

print("joining network...")
print(wifi.radio.connect(ssid=ssid,password=passwd))
# the above gives "ConnectionError: Unknown failure" if ssid/passwd is wrong

print("my IP addr:", wifi.radio.ipv4_address)

# Setup Adafruit IO connection
POOL = socketpool.SocketPool(wifi.radio)
REQUESTS = adafruit_requests.Session(POOL, ssl.create_default_context())
# Initialize an Adafruit IO HTTP API object
IO = IO_HTTP(aio_username, aio_key, REQUESTS)

# Helper function to get updated data from Adafruit.io
def update_data():
    global CURRENT_COLOR,CURRENT_POS,lastColor,lastPos
    #print("Updating data from Adafruit IO")
    try:
        headpos_feed = IO.get_feed(HEAD_POS_FEED)
        headpos_data = IO.receive_data(headpos_feed["key"])
        color_feed = IO.get_feed(COLOR_FEED)
        color_data = IO.receive_data(color_feed["key"])
        CURRENT_POS = headpos_data["value"]
        CURRENT_COLOR = int(color_data["value"][1:], 16)

    # pylint: disable=broad-except
    except Exception as error:
        print(error)

    if (CURRENT_COLOR != lastColor) or (CURRENT_POS != lastPos):
        print("Displaying", hex(CURRENT_COLOR))
        print("Position:",CURRENT_POS)
        leds.fill(CURRENT_COLOR)
        lastColor = CURRENT_COLOR
        lastPos = CURRENT_POS
