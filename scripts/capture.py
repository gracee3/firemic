#!/usr/bin/python3
import json
import os
import sys
import time

import dbus
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

DBusGMainLoop(set_as_default=True)
bus = dbus.SystemBus()
addr = sys.argv[1].upper()
duration = int(sys.argv[2])
objects = dbus.Interface(
    bus.get_object("org.bluez", "/"), "org.freedesktop.DBus.ObjectManager"
).GetManagedObjects()
(root,) = [
    p
    for p, i in objects.items()
    if i.get("org.bluez.Device1", {}).get("Address") == addr
    and i["org.bluez.Device1"]["Connected"]
]
assert objects[root]["org.bluez.Device1"]["Modalias"] == "usb:v0171p0414d0015"
C = "org.bluez.GattCharacteristic1"
D = "org.bluez.GattDescriptor1"
os.umask(0o077)
active = []
loop = GLib.MainLoop()
with open(f"captures/{time.time_ns()}.jsonl", "x") as f:

    def log(path, data):
        line = [time.time_ns(), time.monotonic_ns(), path, data]
        print(json.dumps(line), file=f, flush=True)
        print(path, data[:30], flush=True)

    refs = {}
    enabled = False

    def control(on):
        global enabled
        try:
            output = dbus.Interface(
                bus.get_object("org.bluez", root + "/service004f/char006d"), C
            )
            output.WriteValue(
                dbus.ByteArray(bytes([on])), {"type": dbus.String("request")}
            )
            enabled = on
            log("F2", str(on))
        except dbus.DBusException as e:
            log("error", str(e))

    def changed(interface, values, invalid, path=None):
        if interface == C and "Value" in values and path.startswith(root + "/"):
            log(path.split("/")[-1], bytes(values["Value"]).hex())
            if (
                path.endswith("/service004f/char0061")
                and "--voice" in sys.argv
                and refs.get("desc006f") == "f202"
                and refs.get("desc0064") == "0201"
            ):
                data = bytes(values["Value"])
                pressed = any(data[i : i + 2] == b"\x21\x02" for i in (0, 2))
                if pressed != enabled:
                    control(pressed)

    bus.add_signal_receiver(
        changed,
        "PropertiesChanged",
        "org.freedesktop.DBus.Properties",
        bus_name="org.bluez",
        path_keyword="path",
    )
    try:
        for p, i in sorted(objects.items()):
            if not p.startswith(root + "/"):
                continue
            name = p.split("/")[-1]
            try:
                if i.get(D, {}).get("UUID", "").startswith("00002908"):
                    refs[name] = bytes(
                        dbus.Interface(bus.get_object("org.bluez", p), D).ReadValue({})
                    ).hex()
                    log(name, refs[name])
                if (
                    set(i.get(C, {}).get("Flags", [])) & {"notify", "indicate"}
                    and name != "char0041"
                ):
                    c = dbus.Interface(bus.get_object("org.bluez", p), C)
                    c.StartNotify()
                    active.append(c)
                    log("subscribed", name)
            except dbus.DBusException as e:
                log(name, str(e))
        log("start", str(duration))
        GLib.timeout_add_seconds(duration, loop.quit)
        loop.run()
    finally:
        if enabled:
            control(False)
        for c in active:
            try:
                c.StopNotify()
            except dbus.DBusException:
                pass
        log("end", "")
