"""Log the selected remote's BlueZ battery gauge locally. No polling of the radio."""

import argparse
import json
import os
import time
from pathlib import Path

import dbus


def read(bus, addr):
    objects = dbus.Interface(
        bus.get_object("org.bluez", "/"), "org.freedesktop.DBus.ObjectManager"
    ).GetManagedObjects()
    for obj in objects.values():
        device = obj.get("org.bluez.Device1", {})
        if device.get("Address") == addr and device.get("Connected"):
            return obj.get("org.bluez.Battery1", {}).get("Percentage")
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("address")
    p.add_argument("--seconds", type=int, default=600)
    args = p.parse_args()
    bus = dbus.SystemBus()
    os.umask(0o077)
    Path("captures").mkdir(exist_ok=True)
    end = time.monotonic() + args.seconds
    with open(f"captures/battery-{time.time_ns()}.jsonl", "x") as f:
        print(f.name, flush=True)
        while True:
            level = read(bus, args.address.upper())
            print(
                json.dumps([time.time_ns(), time.monotonic_ns(), "battery", level]),
                file=f,
                flush=True,
            )
            print(int(level) if level is not None else "unavailable", flush=True)
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(10, remaining))


if __name__ == "__main__":
    main()
