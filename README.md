# Keyboard Chattering Fix (Smart Debouncer)

A data-driven, low-level keyboard debouncer for Linux, specialized for hardware with high-latency chatter (like the Dell G15 series).

## The Problem
Many software debouncers use a "fixed" threshold (e.g., 50ms). On some worn-out keyboards, the physical "bounce" can last nearly as long as a real human keypress (40ms+). This causes a "Debounce Paradox":
- If the threshold is low (30ms), chatter gets through.
- If the threshold is high (50ms), real double-typing (like "tt" in "getting") is blocked.

## The Smart Solution
This tool uses **targeted pattern filtering**. By analyzing real-world logs from chattering hardware, we identified that hardware glitches on these devices typically occur in the **15ms - 32ms** range, while human double-typing rarely drops below **45ms**.

This script implements a "Surgical Kill Zone":
1. **Grabs** the raw input device using `libevdev`.
2. **Filters** any Key Down event that occurs within **32ms** of the previous Key Up of the same key.
3. **Emulates** a clean virtual keyboard via `uinput`.

## Installation

### 1. Dependencies
You need `libevdev` and `python-libevdev`.
```bash
sudo pacman -S python-libevdev # Arch
# or
sudo apt install python3-libevdev # Ubuntu/Debian
```

### 2. Setup
Clone the repo and configure your device path in `smart_chatter_fix.py`.
The default path is set to the standard internal keyboard path:
`/dev/input/by-path/platform-i8042-serio-0-event-kbd`

## Usage
Run the script with sudo (required for `uinput` and device grabbing):
```bash
sudo python3 smart_chatter_fix.py
```

### Automation (Systemd)
A service file is included to run this as a background daemon.
1. Update paths in `chattering_fix.sh` and `chattering_fix.service`.
2. Install the service:
```bash
sudo cp chattering_fix.service /etc/systemd/system/
sudo systemctl enable --now chattering_fix.service
```

## Diagnostics
Included is `chatter_probe.py`, a tool to measure your own keyboard's chatter signature. Run it to find your ideal threshold:
```bash
sudo python3 chatter_probe.py
```

## Credits
Based on the original architecture by [w2sv](https://github.com/w2sv/KeyboardChatteringFix-Linux), with logic tuned for high-latency hardware chatter.
