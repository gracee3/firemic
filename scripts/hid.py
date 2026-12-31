#!/usr/bin/python3
import os
import pathlib
import subprocess
import sys
import time

addr = sys.argv[1].lower()
(h,) = [
    p
    for p in pathlib.Path("/sys/bus/hid/devices").glob("0005:0171:0414.*")
    if "hid_uniq=" + addr in (p / "uevent").read_text().lower().splitlines()
]
(node,) = (h / "hidraw").iterdir()
helper = """
import os, sys, pathlib, stat, pwd

p = pathlib.Path("/sys/class/hidraw") / sys.argv[1]
fd = os.open("/dev/" + p.name, os.O_RDWR | os.O_NOFOLLOW)
assert stat.S_ISCHR(os.fstat(fd).st_mode)
assert (p / "device").resolve().name.startswith("0005:0171:0414.")
assert (
    "hid_uniq=" + sys.argv[2] in (p / "device/uevent").read_text().lower().splitlines()
)
os.setgroups([])
os.setgid(pwd.getpwuid(int(os.environ["PKEXEC_UID"])).pw_gid)
os.setuid(int(os.environ["PKEXEC_UID"]))
os.set_inheritable(fd, True)
os.execv("/usr/bin/python3", ["python3", "-I", "-c", sys.argv[3], str(fd)])
"""
reader = """
import os, time, select, json, sys

fd = int(sys.argv[1])


def emit(k, v):
    print(json.dumps([time.time_ns(), time.monotonic_ns(), k, v]), flush=True)


end = time.monotonic() + 120
enabled = False
emit("ready", "")
try:
    while time.monotonic() < end:
        if not select.select([fd], [], [], 0.25)[0]:
            continue
        packet = os.read(fd, 512)
        if not packet:
            break
        emit(
            {240: "char0065", 2: "char0061"}.get(packet[0], hex(packet[0])),
            packet[1:].hex(),
        )
        if packet[0] == 2:
            pressed = packet[1:3].hex() == "2102"
            if pressed != enabled:
                os.write(fd, bytes([242, pressed]))
                enabled = pressed
                emit("F2", str(enabled))
finally:
    if enabled:
        os.write(fd, bytes([242, 0]))
    emit("end", "")
"""
os.umask(0o077)
with open(f"captures/hid-{time.time_ns()}.jsonl", "x") as f:
    print("Saving to", f.name, flush=True)
    subprocess.run(
        ["pkexec", "/usr/bin/python3", "-I", "-c", helper, node.name, addr, reader],
        stdout=f,
        check=True,
    )
