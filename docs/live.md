# Using the remote at your desk

The useful bit is the button. Leave the laptop mic alone, grab the remote, hold the button and say a few words. Release gives us a convenient end of sentence.

## A mic that apps can select

Start with the paired Toshiba and ADDR from the README. You'll need pw-cat and a running PipeWire session. Run this from the repo root.

```bash
/usr/bin/python3 scripts/hid.py "$ADDR" --stdout --seconds 300 | /usr/bin/python3 scripts/live.py
```

Select **Firemic** in the app. Wait for `ready hold`, then hold the mic button for half a second before speaking. The bridge sends silence between presses. It exits with the reader and doesn't change the default input. A small queue drops stale frames if the desktop falls behind.

The pipe carries private button and audio reports in memory. This mode skips capture files. Apps with microphone access could record or transmit audio, so use a local client for private speech. You can test the bridge without a remote with `python3 tests/pipewire_smoke.py`. It creates a temporary source with a synthetic tone and needs pactl and parec.

## Offline dictation

Install Vosk in a virtual environment and unpack a [Vosk model](https://alphacephei.com/vosk/models) in a local directory. Use the model directory itself, not the zip file.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install vosk
MODEL="$HOME/.cache/firemic/vosk-model-small-en-us-0.15"
/usr/bin/python3 scripts/hid.py "$ADDR" --stdout --seconds 300 | .venv/bin/python scripts/live.py --vosk "$MODEL"
```

This mode prints text in the terminal. It skips PipeWire and feeds decoded PCM directly to Vosk. It never types into a window, runs a command or submits a search. To try a previous take, redirect a private HID JSONL file into the same live.py command.
