"""Summarize a private Firemic log without printing report payloads."""

import json
import statistics
import sys


def summarize(rows):
    start = release = None
    packets = []
    invalid = 0
    for _, ns, key, value in rows:
        t = ns / 1e9
        if (
            key == "char0061"
            and value == "00000000"
            and release is None
            and start is not None
        ):
            release = t
        if key == "F2" and value == "True":
            start = t
            release = None
            packets = []
            invalid = 0
        if key == "char0065" and start is not None:
            packets.append(t)
            invalid += int(len(value) != 160 or not value.startswith("b8"))
        if key == "F2" and value == "False" and start is not None:
            yield metrics(start, release, packets, invalid, t)
            start = None
    if start is not None:
        yield metrics(start, release, packets, invalid, None)


def metrics(start, release, packets, invalid, stop):
    gaps = [(b - a) * 1000 for a, b in zip(packets, packets[1:])]
    return dict(
        command_seconds=round(stop - start, 3) if stop else None,
        packets=len(packets),
        unexpected=invalid,
        audio_seconds=round((len(packets) - invalid) * 0.02, 2),
        first_ms=round((packets[0] - start) * 1000, 1) if packets else None,
        release_seconds=round(release - start, 3) if release else None,
        packets_after_release=sum(t > release for t in packets) if release else None,
        median_ms=round(statistics.median(gaps), 2) if gaps else None,
        max_ms=round(max(gaps), 2) if gaps else None,
        gaps_over_50ms=sum(g > 50 for g in gaps),
    )


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path) as f:
            for result in summarize(map(json.loads, f)):
                print(json.dumps(result))
