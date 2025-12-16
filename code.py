# Arcade Control Panel - USB HID Gamepad for RetroPie
# CircuitPython for Raspberry Pi Pico 2
# No external libraries needed

import board
import digitalio
import usb_hid
import time

# Find the gamepad device
gamepad_device = None
for device in usb_hid.devices:
    if device.usage_page == 0x01 and device.usage == 0x05:
        gamepad_device = device
        break

if gamepad_device is None:
    print("ERROR: Gamepad HID device not found!")
    print("Make sure boot.py is in place and you've rebooted.")
    while True:
        time.sleep(1)

# Button configuration: pin -> bit position (0-15)
# Mapped to RetroPie defaults
BUTTON_PINS = {
    board.GP8:  0,   # A      -> Button 1
    board.GP9:  1,   # B      -> Button 2
    board.GP12: 2,   # X      -> Button 3
    board.GP13: 3,   # Y      -> Button 4
    board.GP11: 4,   # L1     -> Button 5
    board.GP10: 5,   # R1     -> Button 6
    board.GP4:  6,   # SELECT -> Button 7
    board.GP5:  7,   # START  -> Button 8
    board.GP7:  8,   # L2     -> Button 9
    board.GP6:  9,   # R2     -> Button 10
}

# D-pad pins
DPAD_PINS = {
    "UP":    board.GP19,
    "DOWN":  board.GP21,
    "LEFT":  board.GP18,
    "RIGHT": board.GP20,
}

def make_input(pin):
    """Create an input pin with pull-up."""
    dio = digitalio.DigitalInOut(pin)
    dio.direction = digitalio.Direction.INPUT
    dio.pull = digitalio.Pull.UP
    return dio

# Initialize pins
buttons = {pin: make_input(pin) for pin in BUTTON_PINS}
dpad = {name: make_input(pin) for name, pin in DPAD_PINS.items()}

# Track previous states
prev_buttons = {pin: True for pin in BUTTON_PINS}  # True = not pressed
prev_dpad = {name: True for name in DPAD_PINS}

# D-pad to hat switch mapping
# Hat values: 0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW
HAT_MAP = {
    (True,  False, False, False): 0,  # Up
    (True,  False, False, True):  1,  # Up+Right
    (False, False, False, True):  2,  # Right
    (False, True,  False, True):  3,  # Down+Right
    (False, True,  False, False): 4,  # Down
    (False, True,  True,  False): 5,  # Down+Left
    (False, False, True,  False): 6,  # Left
    (True,  False, True,  False): 7,  # Up+Left
}

# Report: buttons_low, buttons_high, hat, x_axis, y_axis
report = bytearray(5)
button_state = 0
last_hat = 0x0F  # Centered (null state)

def send_report():
    """Send the HID report."""
    report[0] = button_state & 0xFF
    report[1] = (button_state >> 8) & 0xFF
    report[2] = last_hat
    report[3] = 0  # X axis centered
    report[4] = 0  # Y axis centered
    gamepad_device.send_report(report)

print("Arcade Gamepad Active")
send_report()  # Initialize with all released

while True:
    changed = False
    
    # Handle buttons
    for pin, bit in BUTTON_PINS.items():
        current = buttons[pin].value  # True = not pressed, False = pressed
        if current != prev_buttons[pin]:
            prev_buttons[pin] = current
            if not current:  # Pressed
                button_state |= (1 << bit)
            else:  # Released
                button_state &= ~(1 << bit)
            changed = True
    
    # Handle D-pad
    dpad_changed = False
    for name in DPAD_PINS:
        current = dpad[name].value
        if current != prev_dpad[name]:
            prev_dpad[name] = current
            dpad_changed = True
    
    if dpad_changed:
        dpad_state = (
            not dpad["UP"].value,
            not dpad["DOWN"].value,
            not dpad["LEFT"].value,
            not dpad["RIGHT"].value,
        )
        hat_value = HAT_MAP.get(dpad_state, 0x0F)  # 0x0F = centered
        if hat_value != last_hat:
            last_hat = hat_value
            changed = True
    
    if changed:
        send_report()
    
    time.sleep(0.005)  # 5ms debounce