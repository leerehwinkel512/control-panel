# boot.py - USB HID Configuration
# Place in root of CIRCUITPY drive

import usb_hid

# Enable gamepad HID device
# This ensures the Pico appears as a gamepad to the host
GAMEPAD_REPORT_DESCRIPTOR = bytes((
    0x05, 0x01,  # Usage Page (Generic Desktop)
    0x09, 0x05,  # Usage (Game Pad)
    0xA1, 0x01,  # Collection (Application)
    0x85, 0x04,  #   Report ID (4)
    # 16 buttons
    0x05, 0x09,  #   Usage Page (Button)
    0x19, 0x01,  #   Usage Minimum (1)
    0x29, 0x10,  #   Usage Maximum (16)
    0x15, 0x00,  #   Logical Minimum (0)
    0x25, 0x01,  #   Logical Maximum (1)
    0x75, 0x01,  #   Report Size (1)
    0x95, 0x10,  #   Report Count (16)
    0x81, 0x02,  #   Input (Data,Var,Abs)
    # Hat switch (D-pad)
    0x05, 0x01,  #   Usage Page (Generic Desktop)
    0x09, 0x39,  #   Usage (Hat switch)
    0x15, 0x00,  #   Logical Minimum (0)
    0x25, 0x07,  #   Logical Maximum (7)
    0x35, 0x00,  #   Physical Minimum (0)
    0x46, 0x3B, 0x01,  # Physical Maximum (315)
    0x65, 0x14,  #   Unit (Degrees)
    0x75, 0x04,  #   Report Size (4)
    0x95, 0x01,  #   Report Count (1)
    0x81, 0x42,  #   Input (Data,Var,Abs,Null)
    0x75, 0x04,  #   Report Size (4) - padding
    0x95, 0x01,  #   Report Count (1)
    0x81, 0x03,  #   Input (Const,Var,Abs)
    # Joystick axes (included for compatibility)
    0x09, 0x30,  #   Usage (X)
    0x09, 0x31,  #   Usage (Y)
    0x15, 0x81,  #   Logical Minimum (-127)
    0x25, 0x7F,  #   Logical Maximum (127)
    0x75, 0x08,  #   Report Size (8)
    0x95, 0x02,  #   Report Count (2)
    0x81, 0x02,  #   Input (Data,Var,Abs)
    0xC0,        # End Collection
))

gamepad = usb_hid.Device(
    report_descriptor=GAMEPAD_REPORT_DESCRIPTOR,
    usage_page=0x01,
    usage=0x05,
    report_ids=(4,),
    in_report_lengths=(5,),
    out_report_lengths=(0,),
)

usb_hid.enable((gamepad,))