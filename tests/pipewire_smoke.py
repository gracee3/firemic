"""Manual integration test. Publish a synthetic 500 Hz tone and sample only Firemic."""

import array
import ctypes as c
import json
import math
import subprocess as sp
import sys
import time


def default():
    return sp.check_output(["pactl", "get-default-source"])


before = default()
assert b"\tfiremic\t" not in sp.check_output(["pactl", "list", "short", "sources"])
lib = c.CDLL("libopus.so.0")
lib.opus_encoder_create.restype = c.c_void_p
enc = c.c_void_p(lib.opus_encoder_create(16000, 1, 2051, None))
lib.opus_encoder_ctl(enc, 4002, 32000)
lib.opus_encoder_ctl(enc, 4006, 0)
pcm = (c.c_short * 320)(*[int(4000 * math.sin(i * math.pi / 16)) for i in range(320)])
buf = c.create_string_buffer(80)
with sp.Popen([sys.executable, "scripts/live.py"], stdin=sp.PIPE, text=True) as proc:
    time.sleep(0.6)
    assert before == default()
    assert b"\tfiremic\t" in sp.check_output(["pactl", "list", "short", "sources"])
    record = sp.Popen(
        [
            "timeout",
            "2",
            "parec",
            "--raw",
            "--device=firemic",
            "--channels=1",
            "--rate=16000",
            "--latency-msec=30",
        ],
        stdout=sp.PIPE,
    )
    for n in range(50):
        assert lib.opus_encode(enc, pcm, 320, buf, 80) == 80
        print(
            json.dumps([0, n, "char0065", buf.raw.hex()]), file=proc.stdin, flush=True
        )
        time.sleep(0.02)
    samples = array.array("h", record.communicate(timeout=4)[0])
    print(len(samples), max(map(abs, samples)))
    assert max(map(abs, samples)) > 1000
    assert max(map(abs, samples[-3200:])) < 100
    proc.stdin.close()
    assert proc.wait(timeout=3) == 0
lib.opus_encoder_destroy(enc)
assert before == default()
