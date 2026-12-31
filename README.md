# firemic

I paired a Toshiba Fire TV remote with my Linux laptop to see if I could get audio out of it. The first thing it did was open desktop search.

Turns out the mic button sends a keyboard shortcut. Answer it with two bytes (`f2 01`) and the remote starts sending Opus packets. The audio sounds surprisingly good for something that spends most of its life between couch cushions.

This is a push-to-talk recorder. It saves a WAV locally. The remote runs its stock firmware on two AAAs.

## What works

| Remote | Result |
| --- | --- |
| Toshiba YKF470 (shows up as `AR`) | Push-to-talk works. Tested a 61-second hold on Linux. |
| Amazon Fire TV branded lookalike | Untested. The recorder currently checks for the Toshiba HID IDs. |

## Try it

Pair the remote in your Bluetooth settings first. On Debian or Ubuntu you'll need BlueZ, Python 3, libopus and pkexec.

```sh
git clone https://github.com/gracee3/firemic.git
cd firemic
mkdir -p -m 700 captures recordings
bluetoothctl devices Connected
```

Copy the remote's Bluetooth address and paste it when prompted.

```sh
read -rp 'Remote address > ' ADDR
/usr/bin/python3 scripts/hid.py "$ADDR"
```

If you need permission to open the remote, pkexec will ask. The helper drops privileges before reading any reports. Wait for `ready hold`.

Hold the mic button, give it half a second, say something and release. While the reader runs, Linux gives it exclusive access to the Toshiba's keyboard events. This should keep Search out of the way. All the remote's keyboard shortcuts come back when the reader exits. The reader exits after two minutes. Use one take per run because the decoder joins all the audio packets together.

Decode the latest capture and play it back with your favorite WAV player.

```sh
/usr/bin/python3 scripts/decode.py "$(ls -t captures/hid-*.jsonl | head -1)" "recordings/take-$(date +%s).wav"
```

Keep the logs private. They contain raw audio and button presses. The Bluetooth inventory can include serial numbers. Git ignores both output directories.

## Packet trivia

The first recording was 72 packets. Each one held 80 bytes of Opus, or 20 ms of audio. That's 32 kbps over Bluetooth LE. We decoded it to 16 kHz mono PCM. The first packet took about 300 ms to show up, hence the pause before talking.

Credit to [justanotheruseer/fire-remote-client](https://github.com/justanotheruseer/fire-remote-client) for documenting the mic handshake and Opus format on another Fire TV remote. That saved a lot of guessing.

- [Use Firemic as a PipeWire input or dictate offline](docs/live.md)
- [HID reports and GATT inventory](docs/protocol.md)
- [Bench notes](docs/findings.md)
- [Hardware and FCC photos](docs/hardware.md)

[Experiment guide](docs/experiments.md) covers tap-to-toggle, longer runs, battery logging and reconnects. On the YKF470, audio stopped on release even when the laptop left the mic enabled.

If you've got another model, open an issue with the model number and what worked. Please leave out addresses, serial numbers and raw captures.

## Hacking on it

The optional GATT scripts need python3-dbus and python3-gi. Run these separately from the recorder. The second command listens for notifications for 30 seconds.

```sh
/usr/bin/python3 scripts/enumerate.py "$ADDR" > captures/inventory.txt
/usr/bin/python3 scripts/capture.py "$ADDR" 30
/usr/bin/python3 -m unittest discover -s tests
```

MIT licensed.
