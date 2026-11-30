import droid_lights,droid_sound
import droid_motors
import time,random

soundWaitTime = 3.0
soundLastTime = time.monotonic()

headWaitTime = 8.0
headLastTime = time.monotonic()
headAngle = 90

droid_motors.initialize()

from adafruit_ble import BLERadio
from adafruit_ble.advertising.standard import ProvideServicesAdvertisement
from adafruit_ble.services.nordic import UARTService
from adafruit_bluefruit_connect.packet import Packet

# Only the packet classes that are imported will be known to Packet.
from adafruit_bluefruit_connect.button_packet import ButtonPacket

ble = BLERadio()
uart_server = UARTService()
advertisement = ProvideServicesAdvertisement(uart_server)

while True:
    droid_lights.updateColor(None)
    print("WAITING...")
    # Advertise when not connected.
    ble.start_advertising(advertisement)
    while not ble.connected:
        droid_lights.updateColor(None)
        if (time.monotonic()-soundLastTime)>soundWaitTime:
            #droid_lights.updateColor(droid_lights.RED)
            droid_sound.playRandom()
            soundLastTime = time.monotonic()
            soundWaitTime = random.randint(4,8)
        pass

    # Connected
    ble.stop_advertising()
    print("CONNECTED")

    # Loop and read packets
    while ble.connected:
        droid_lights.updateColor(None)
        #droid_motors.lookat(headAngle,2)
        #if (time.monotonic()-headLastTime)>headWaitTime:
        #    headAngle = random.randint(0,180)
        #    headLastTime = time.monotonic()
        #    headWaitTime = random.randint(2,15)
        if (time.monotonic()-soundLastTime)>soundWaitTime:
            #droid_lights.updateColor(droid_lights.RED)
            droid_sound.playRandom()
            soundLastTime = time.monotonic()
            soundWaitTime = random.randint(4,8)


        # Keeping trying until a good packet is received
        try:
            packet = Packet.from_stream(uart_server)
        except ValueError:
            continue

        # Only handle button packets
        if isinstance(packet, ButtonPacket) and packet.pressed:
            if packet.button == ButtonPacket.UP:
                print("Button UP")
                droid_motors.forward()
            if packet.button == ButtonPacket.DOWN:
                print("Button DOWN")
                droid_motors.backward()
            if packet.button == ButtonPacket.LEFT:
                print("Button LEFT")
                droid_motors.turnLeft()
            if packet.button == ButtonPacket.RIGHT:
                print("Button RIGHT")
                droid_motors.turnRight()
            if packet.button == ButtonPacket.BUTTON_1:
                print("Button 1")
                droid_motors.look(0)
            if packet.button == ButtonPacket.BUTTON_2:
                print("Button 2")
                droid_motors.look(180)
            if packet.button == ButtonPacket.BUTTON_3:
                droid_motors.look(90)
                print("Button 3")
            if packet.button == ButtonPacket.BUTTON_4:
                print("Button 4")
        elif isinstance(packet, ButtonPacket) and not packet.pressed:
            droid_motors.stall()