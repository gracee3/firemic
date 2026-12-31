#!/usr/bin/python3
"""Open only the selected Toshiba, then run the reader without privileges."""

import argparse
import contextlib
import os
import subprocess
import sys
import time
from pathlib import Path

HELPER = """
import os, sys, pwd, re, pathlib

addr, reader, *args = sys.argv[1:]
if not re.fullmatch(r"(?:[a-f0-9]{2}:){5}[a-f0-9]{2}", addr):
    sys.exit("Invalid address")
devices = [
    p.resolve()
    for p in pathlib.Path("/sys/bus/hid/devices").glob("0005:0171:0414.*")
    if "hid_uniq=" + addr in (p / "uevent").read_text().lower().splitlines()
]
if not devices:
    sys.exit(75)
if len(devices) != 1:
    sys.exit("Expected one connected Toshiba")
h = devices[0]


def acquire(node, path, flags):
    fd = os.open(path, flags | os.O_NOFOLLOW)
    if os.fstat(fd).st_rdev != os.makedev(
        *map(int, (node / "dev").read_text().split(":"))
    ):
        sys.exit("Device changed")
    os.set_inheritable(fd, True)
    return str(fd)


(raw,) = (h / "hidraw").iterdir()
fd = acquire(raw, "/dev/" + raw.name, os.O_RDWR)
events = [
    acquire(e, "/dev/input/" + e.name, os.O_RDONLY)
    for e in h.glob("input/input*/event*")
    if int((e.parent / "capabilities/ev").read_text(), 16) & 2
]
if not events:
    sys.exit("No keyboard interface")
if os.getuid() == 0:
    uid = int(os.environ["PKEXEC_UID"])
    os.setgroups([])
    os.setgid(pwd.getpwuid(uid).pw_gid)
    os.setuid(uid)
os.execv("/usr/bin/python3", ["python3", "-I", reader, fd, ",".join(events), *args])
"""


def connected(addr):
    for h in Path("/sys/bus/hid/devices").glob("0005:0171:0414.*"):
        try:
            if "hid_uniq=" + addr in (h / "uevent").read_text().lower().splitlines():
                (raw,) = (h / "hidraw").iterdir()
                keys = [
                    e
                    for e in h.glob("input/input*/event*")
                    if int((e.parent / "capabilities/ev").read_text(), 16) & 2
                ]
                if keys:
                    return os.access("/dev/" + raw.name, os.R_OK | os.W_OK) and all(
                        os.access("/dev/input/" + e.name, os.R_OK) for e in keys
                    )
        except (FileNotFoundError, ValueError):
            continue
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("address")
    p.add_argument("--mode", choices=["hold", "host", "latch"], default="hold")
    p.add_argument("--seconds", type=int, default=120)
    p.add_argument(
        "--reconnect",
        action="store_true",
        help="Wait for BlueZ to restore the paired device",
    )
    p.add_argument(
        "--stdout",
        action="store_true",
        help="Stream private JSON reports to a local pipe instead of disk",
    )
    args = p.parse_args()
    if args.stdout and sys.stdout.isatty():
        p.error("Pipe --stdout into live.py")
    if args.mode == "host" and args.reconnect:
        p.error("Host mode requires a fresh manual start")
    if os.getuid() == 0:
        p.error("Run as your desktop user")
    if args.seconds <= 0:
        p.error("Choose a positive duration")
    os.umask(0o077)
    Path("captures").mkdir(exist_ok=True)
    deadline = time.monotonic() + args.seconds
    addr = args.address.lower()
    while time.monotonic() < deadline:
        direct = connected(addr)
        if direct is None:
            if not args.reconnect:
                p.error("Toshiba unavailable. Wake it with a directional key.")
            time.sleep(1)
            continue
        target = (
            contextlib.nullcontext(sys.stdout)
            if args.stdout
            else open(f"captures/hid-{time.time_ns()}.jsonl", "x")
        )
        with target as f:
            if not args.stdout:
                print("Saving to", f.name, flush=True)
            cmd = [
                "/usr/bin/python3",
                "-I",
                "-c",
                HELPER,
                addr,
                str(Path(__file__).resolve().with_name("reader.py")),
                args.mode,
                str(deadline),
            ]
            result = subprocess.run(cmd if direct else ["pkexec", *cmd], stdout=f)
        if result.returncode == 0:
            break
        if result.returncode != 75 or not args.reconnect:
            raise SystemExit(result.returncode)
        print("Disconnected. Waiting for BlueZ...", file=sys.stderr, flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
