import libevdev
import time
import sys
from collections import deque

# Tuned Chatter Probe (Reduced False Positives)
DEV_PATH = "/dev/input/by-path/platform-i8042-serio-0-event-kbd"

def probe():
    try:
        fd = open(DEV_PATH, "rb")
        device = libevdev.Device(fd)
    except PermissionError:
        print("Error: Need sudo to read input devices.")
        sys.exit(1)

    print(f"--- [PROBE ACTIVE: {device.name}] ---")
    print("Tuned for high-speed typing. Watching for hardware stutters...")
    
    history = {} 
    last_up = {} 

    while True:
        try:
            for event in device.events():
                if not event.matches(libevdev.EV_KEY):
                    continue
                
                code = event.code
                key_name = str(code.name)
                now = event.sec + (event.usec / 1000000.0)

                if event.value == 0: # Key Up
                    last_up[code] = now
                
                elif event.value == 1: # Key Down
                    if code not in history:
                        history[code] = deque(maxlen=5)
                    
                    prev_up = last_up.get(code)
                    history[code].append(now)

                    if prev_up:
                        gap_ms = (now - prev_up) * 1000
                        # Only flag if it's ridiculously fast (< 25ms)
                        if gap_ms < 25:
                            print(f"[{time.strftime('%H:%M:%S')}] !!! HARDWARE BOUNCE: {key_name:<12} | Gap: {gap_ms:6.2f}ms")
                    
                    # Watch for high-frequency bursts (3 presses in < 120ms)
                    if len(history[code]) >= 3:
                        burst_window = (history[code][-1] - history[code][-3]) * 1000
                        if burst_window < 120:
                            print(f"[{time.strftime('%H:%M:%S')}] *** STUTTER BURST: {key_name} ({burst_window:.0f}ms window) ***")
        except KeyboardInterrupt:
            print("\nStopping probe...")
            break

if __name__ == "__main__":
    probe()
