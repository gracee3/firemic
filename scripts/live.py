"""Read Firemic JSONL from stdin. Publish a local PipeWire source or print offline speech."""

import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

from decode import packets


def microphone(lines):
    # Keep the graph running even with no listeners. Never replay a backlog on attach.
    cmd = [
        "pw-cat",
        "--raw",
        "--playback",
        "--target",
        "0",
        "--rate",
        "16000",
        "--channels",
        "1",
        "--format",
        "s16",
        "--latency",
        "20ms",
        "-P",
        "{ media.class = Audio/Source node.name = firemic node.description = Firemic priority.session = 1 node.always-process = true }",
        "-",
    ]
    frames = queue.Queue(maxsize=10)
    errors = []
    done = threading.Event()

    def receive():
        try:
            for _, key, data in packets(lines):
                if key == "char0065":
                    try:
                        frames.put_nowait((time.monotonic(), data))
                    except queue.Full:
                        pass
        except Exception as exc:
            errors.append(exc)
        finally:
            done.set()

    with subprocess.Popen(cmd, stdin=subprocess.PIPE, bufsize=0, pipesize=4096) as proc:
        threading.Thread(target=receive, daemon=True).start()
        try:
            while not done.is_set() or not frames.empty():
                try:
                    stamp, pcm = frames.get_nowait()
                    if time.monotonic() - stamp > 0.3:
                        continue
                except queue.Empty:
                    pcm = bytes(640)
                proc.stdin.write(pcm)
        finally:
            proc.stdin.close()
            proc.terminate()
    if errors:
        raise errors[0]


def transcribe(lines, path):
    if not path.is_dir():
        raise ValueError("Supply an unpacked local Vosk model directory")
    from vosk import KaldiRecognizer, Model

    model = Model(str(path.resolve()))
    recognizer = None

    def output(result):
        text = json.loads(result)["text"]
        if text:
            print(text, flush=True)

    for _, key, data in packets(lines):
        if key == "char0065":
            if recognizer is None:
                recognizer = KaldiRecognizer(model, 16000)
            if recognizer.AcceptWaveform(data):
                output(recognizer.Result())
        elif key in ("F2", "end", "disconnect") and recognizer is not None:
            output(recognizer.FinalResult())
            recognizer = None
    if recognizer is not None:
        output(recognizer.FinalResult())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vosk", type=Path, metavar="MODEL_DIR")
    args = parser.parse_args()
    try:
        if args.vosk:
            transcribe(sys.stdin, args.vosk)
        else:
            with os.fdopen(os.dup(sys.stdin.fileno()), "rb", buffering=0) as source:
                microphone(source)
    except KeyboardInterrupt:
        pass
