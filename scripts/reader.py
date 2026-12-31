"""Receive HID reports on inherited descriptors. Closing the event fd releases EVIOCGRAB."""

import errno
import fcntl
import json
import os
import select
import signal
import sys
import time


def emit(key, value):
    print(json.dumps([time.time_ns(), time.monotonic_ns(), key, value]), flush=True)
    if key in ("ready", "F2", "end", "first", "stall"):
        print(key, value, file=sys.stderr, flush=True)


def run(fd, events, mode, seconds):
    for event in events:
        fcntl.ioctl(event, 0x40044590, 1)
    enabled = down = False
    last = started = None

    def control(on):
        nonlocal enabled, last, started
        if os.write(fd, bytes([0xF2, on])) != 2:
            raise OSError("Short HID write")
        started = time.monotonic()
        enabled = on
        last = None
        emit("F2", str(on))

    end = time.monotonic() + seconds
    emit("ready", mode)
    try:
        if mode == "host":
            control(True)
        while time.monotonic() < end:
            if not select.select([fd], [], [], 0.1)[0]:
                if (
                    enabled
                    and mode != "host"
                    and time.monotonic() - (last or started) > 1
                ):
                    emit("stall", "No audio for one second")
                    control(False)
                continue
            packet = os.read(fd, 512)
            if not packet:
                raise OSError(errno.ENODEV, "Disconnected")
            emit(
                {240: "char0065", 2: "char0061"}.get(packet[0], hex(packet[0])),
                packet[1:].hex(),
            )
            if packet[0] == 240:
                if last is None:
                    emit("first", "audio")
                last = time.monotonic()
            if packet[0] == 2:
                pressed = b"\x21\x02" in (packet[1:3], packet[3:5])
                if mode == "hold" and pressed != enabled:
                    control(pressed)
                elif mode == "latch" and pressed and not down:
                    control(not enabled)
                elif mode == "host" and pressed:
                    break
                down = pressed
    finally:
        if enabled:
            control(False)
        emit("end", "")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    remaining = float(sys.argv[4]) - time.monotonic()
    if remaining > 0:
        try:
            run(
                int(sys.argv[1]),
                list(map(int, sys.argv[2].split(","))),
                sys.argv[3],
                remaining,
            )
        except KeyboardInterrupt:
            sys.exit(0)
        except OSError as exc:
            if exc.errno not in (errno.ENODEV, errno.EIO, errno.ENXIO):
                raise
            emit("disconnect", "")
            sys.exit(75)
