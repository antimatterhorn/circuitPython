import board
import digitalio
import analogio
import rotaryio
import usb_hid
import time
from math import floor,sin,pi

from adafruit_hid.gamepad import Gamepad

def sinc(x):
    return sin(x)/x

def dougFilter(val,av):
    sens = 0.1
    av += val*sens - sens*av
    av = int(av)
    return floor(av/100),av #range_map(val, 0, 655, -127, 127)

def mikeFilter(val,prevVal,dt,freq):
    delta = val-prevVal
    val = prevVal + min(abs(delta),1000)*delta/(abs(delta)+1e-5)
    return val


gp = Gamepad(usb_hid.devices)

'''
pins = [board.D10,board.D11]
buttons = [digitalio.DigitalInOut(pin) for pin in pins]

for button in buttons:
    button.direction = digitalio.Direction.INPUT
    button.pull = digitalio.Pull.DOWN

while True:
    for button in buttons:
        print(button.value)
    time.sleep(0.1)
'''

print("starting...")


#latch_pin = digitalio.DigitalInOut(board.A5)
#sr = adafruit_74hc595.ShiftRegister74HC595(board.SPI(), latch_pin)
#epins = [sr.get_pin(n) for n in range(8)]
# Create some buttons. The physical buttons are connected
# to ground on one side and these and these pins on the other.
#button_pins = (board.A1, board.D11, board.D12, board.D13)
#board.A4,board.A5,
#board.D5,board.D11
#board.D13
button_pins = (board.D6,board.D9,board.D10,board.D12)
encoder1 = rotaryio.IncrementalEncoder(board.A4,board.A5)
encoder2 = rotaryio.IncrementalEncoder(board.D5,board.D11)
#encoder3 = rotaryio.IncrementalEncoder(board.A4,board.A5)
last_position1 = 0
last_position2 = 0

# Map the buttons to button numbers on the Gamepad.
# gamepad_buttons[i] will send that button number when buttons[i]
# is pushed.
gamepad_buttons = (1,2,3,4,5,6,7,8,9,10)

buttons = [digitalio.DigitalInOut(pin) for pin in button_pins]
#buttons += epins

print(buttons)
for button in buttons:
    button.direction = digitalio.Direction.INPUT
    button.pull = digitalio.Pull.UP

# Connect an analog two-axis joystick to A4 and A5.
ax = analogio.AnalogIn(board.A0)
ay = analogio.AnalogIn(board.A1)

# Equivalent of Arduino's map() function.
def range_map(x, in_min, in_max, out_min, out_max):
    return (x - in_min) * (out_max - out_min) // (in_max - in_min) + out_min


val = ax.value
thisTime = time.monotonic()
xavg = yavg = 0
count = 0
while True:
    position1 = encoder1.position
    position2 = encoder2.position
    if last_position1 is None or position1 != last_position1:
        if (last_position1 - position1) < 0:
            gpbutton = gamepad_buttons[4]
        else:
            gpbutton = gamepad_buttons[5]
        last_position1 = position1
        gp.press_buttons(gpbutton)
        time.sleep(0.01)
        gp.release_buttons(gpbutton)
        print(" press", gpbutton, end="")
    if last_position2 is None or position2 != last_position2:
        if (last_position2 - position2) < 0:
            gpbutton = gamepad_buttons[6]
        else:
            gpbutton = gamepad_buttons[7]
        last_position2 = position2
        gp.press_buttons(gpbutton)
        time.sleep(0.01)
        gp.release_buttons(gpbutton)
        print(" press", gpbutton, end="")

    # Buttons are grounded when pressed (.value = False).
    for i, button in enumerate(buttons):
        gamepad_button_num = gamepad_buttons[i]
        if button.value:
            gp.release_buttons(gamepad_button_num)
            #print(" release", gamepad_button_num, end="")
        else:
            gp.press_buttons(gamepad_button_num)
            print(" press", gamepad_button_num, end="")
    #for i, pin in enumerate(epins):
    #    if(pin.value):
    #        print("pin%d = %s"%(i,pin.value))
    dt = time.monotonic() - thisTime
    thisTime = time.monotonic()
    xval,xavg = dougFilter(ax.value,xavg)
    yval,yavg = dougFilter(ay.value,yavg)

    '''
    if count < 50:
        tot += ax.value
        count +=1
    else:
        tot = tot / count
        count = 0
        val = tot
        print((val,))
    '''

    # Convert range[0, 65535] to -127 to 127
    gp.move_joysticks(
        x=range_map(xval, 0, 655, -127, 127),
        y=range_map(yval, 0, 655, -127, 127),
    )

    time.sleep(0.01)