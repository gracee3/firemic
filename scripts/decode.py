#!/usr/bin/python3
import ctypes as c
import json
import os
import statistics
import sys
import wave


def packets(lines):
    opus = c.CDLL("libopus.so.0")
    err = c.c_int()
    opus.opus_decoder_create.restype = c.c_void_p
    dec = c.c_void_p(opus.opus_decoder_create(16000, 1, c.byref(err)))
    if err.value or not dec:
        raise RuntimeError(err.value)
    pcm = (c.c_int16 * 320)()
    try:
        for line in lines:
            _, t, key, data = json.loads(line)
            if key == "F2" and data == "True":
                opus.opus_decoder_ctl(dec, 4028)  # OPUS_RESET_STATE
            if key != "char0065":
                yield t, key, data
                continue
            packet = bytes.fromhex(data)
            if len(packet) != 80 or packet[0] != 0xB8:
                raise ValueError("Unexpected F0 framing")
            n = opus.opus_decode(dec, packet, len(packet), pcm, 320, 0)
            if n != 320:
                raise ValueError(f"Opus returned {n}")
            yield t, key, bytes(pcm)
    finally:
        opus.opus_decoder_destroy(dec)


def decode(src, dest):
    times = []
    frames = []
    with open(src) as f:
        for t, key, data in packets(f):
            if key == "char0065":
                times.append(t)
                frames.append(data)
    if not frames:
        raise ValueError("No F0 packets")
    with open(dest, "xb") as out, wave.open(out, "wb") as w:
        os.fchmod(out.fileno(), 0o600)
        w.setparams((1, 2, 16000, 0, "NONE", "NONE"))
        w.writeframes(b"".join(frames))
    gaps = [(b - a) / 1e6 for a, b in zip(times, times[1:])]
    print(len(times), "frames", len(times) * 0.02, "seconds")
    if gaps:
        print("median/max arrival gap ms", statistics.median(gaps), max(gaps))


if __name__ == "__main__":
    decode(*sys.argv[1:])
