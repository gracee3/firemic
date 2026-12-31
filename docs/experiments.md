# Experiments

Start in the repo with `ADDR` set as in the README. Run one reader at a time. The timer starts before the authentication dialog. Keep the remote near you and only record with everyone's permission.

## What happens if we skip the button?

```sh
/usr/bin/python3 scripts/hid.py "$ADDR" --mode host --seconds 15
```

This sends F2 01 immediately after setup, so treat the mic as live. Press the mic key to stop early. Our first four-second trial produced zero audio reports. The command going through hidraw doesn't mean the firmware accepted it.

## Does the button have to stay down?

```sh
/usr/bin/python3 scripts/hid.py "$ADDR" --mode latch --seconds 45
```

Hold for one second, release, count to five out loud, then tap again. The reader skips the stop command on release. A second press sends stop. If no audio packet arrives for a second in hold or latch mode, the reader resets the latch and prints a stall warning. In that case another press starts a new take. The timer bounds the whole session.

## How long will it run?

```sh
/usr/bin/python3 scripts/hid.py "$ADDR" --seconds 150
/usr/bin/python3 scripts/stats.py "$(ls -t captures/hid-*.jsonl | head -1)"
```

Hold the mic for a minute, then release. Compare the first packet delay, button duration and decoded duration. A long gap followed by a burst can be host scheduling. We don't have a packet counter, so the gap count can't tell us how many packets were lost. Decode the log to check that libopus accepts every frame.

## Battery

In another terminal, log the cached BlueZ percentage every ten seconds. This needs python3-dbus.

```sh
/usr/bin/python3 scripts/battery.py "$ADDR" --seconds 3600
```

Use matching fresh cells and log the battery chemistry, hours connected, actual audio minutes and number of starts. Compare idle and active runs separately. The reported percentage can bounce with load. A discharge to shutdown at a known duty cycle will tell us more than extrapolating from a few percentage points.

## Walking out of range

```sh
/usr/bin/python3 scripts/hid.py "$ADDR" --reconnect --seconds 300
```

Let the remote sleep or take it out of range, then wake it with a directional key. The reader watches for the same address and HID IDs to return through BlueZ. It opens a new log and waits for a fresh mic press. It doesn't scan, re-pair or start audio by itself. You may get another pkexec prompt. The timer includes disconnected time. Test success means a second playable recording after the link comes back.
