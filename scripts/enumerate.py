#!/usr/bin/python3
import datetime
import pathlib
import sys

import dbus


def inspect(addr):
    bus = dbus.SystemBus()
    objects = dbus.Interface(
        bus.get_object("org.bluez", "/"), "org.freedesktop.DBus.ObjectManager"
    ).GetManagedObjects()
    (root,) = [
        p
        for p, i in objects.items()
        if i.get("org.bluez.Device1", {}).get("Address") == addr.upper()
    ]
    d = objects[root]["org.bluez.Device1"]
    print(
        datetime.datetime.now().astimezone().isoformat(), addr, d["Name"], d["Modalias"]
    )
    for k in ("Paired", "Connected", "ServicesResolved", "UUIDs"):
        print(k, *d[k]) if k == "UUIDs" else print(k, bool(d[k]))
    for p, i in sorted(objects.items()):
        if p.startswith(root + "/"):
            for a in i.values():
                if "UUID" in a:
                    print(
                        p[len(root) + 1 :],
                        a["UUID"],
                        ",".join(a.get("Flags", [])),
                        bytes(a.get("Value", [])).hex(),
                    )
    for h in pathlib.Path("/sys/bus/hid/devices").glob("0005:*"):
        if (
            "hid_uniq=" + addr.lower()
            in (h / "uevent").read_text().lower().splitlines()
        ):
            print(h.name, (h / "report_descriptor").read_bytes().hex())


if __name__ == "__main__":
    inspect(sys.argv[1])
