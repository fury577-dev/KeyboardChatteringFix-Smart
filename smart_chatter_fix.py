import libevdev
import sys

# Smart Debouncer for Dell G15
# Specifically targets hardware chatter < 32ms
# Allows human double-typing > 40ms

DEV_PATH = "/dev/input/by-path/platform-i8042-serio-0-event-kbd"
THRESHOLD_MS = 32 

def run_fix():
    try:
        fd = open(DEV_PATH, "rb")
        device = libevdev.Device(fd)
        device.grab() # Take exclusive control of the hardware
        
        # Create a virtual clean keyboard
        ui_dev = device.create_uinput_device()
    except PermissionError:
        print("Error: Need sudo.")
        sys.exit(1)

    last_up_time = {} # code -> timestamp_us

    while True:
        for event in device.events():
            # Pass through non-key events (like LEDs) immediately
            if not event.matches(libevdev.EV_KEY):
                ui_dev.send_events([event, libevdev.InputEvent(libevdev.EV_SYN.SYN_REPORT, 0)])
                continue

            # Pass through key-hold events (value 2)
            if event.value == 2:
                ui_dev.send_events([event, libevdev.InputEvent(libevdev.EV_SYN.SYN_REPORT, 0)])
                continue

            now_us = event.sec * 1000000 + event.usec
            code = event.code

            if event.value == 0: # Key Up
                last_up_time[code] = now_us
                ui_dev.send_events([event, libevdev.InputEvent(libevdev.EV_SYN.SYN_REPORT, 0)])
            
            elif event.value == 1: # Key Down
                prev_up = last_up_time.get(code)
                
                if prev_up is None or (now_us - prev_up) > (THRESHOLD_MS * 1000):
                    # It's a real press!
                    ui_dev.send_events([event, libevdev.InputEvent(libevdev.EV_SYN.SYN_REPORT, 0)])
                else:
                    # It's a chatter bounce - DROP IT
                    pass

if __name__ == "__main__":
    run_fix()
