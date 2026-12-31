# 2026-12-31

- 15:51:58 AR paired, bonded, connected and services resolved. Battery 42%. Firmware string 52503601. Nine services, 35 characteristics and 23 descriptors exposed by BlueZ. See [protocol](protocol.md) and private captures/inventory.txt. btmon lacked monitor permission. Wireshark and tshark were absent. Saved application reports, not link-layer traces.
- 15:53:15 Right yielded 4f0000 then zero. Mic tap (~99 ms) and hold (~4.94 s) yielded 21020000 then zero on 0061. No F0 stream during passive presses.
- 15:53–15:54 BlueZ accepted notification subscriptions but denied the F2 write with NotAuthorized. Overlapping listeners saw repeated events. Use only hid.py for subsequent recording.
- 15:54:32 Direct hidraw received ID 02 usage 0221. Writing f2 01 yielded F0 after 301 ms. Release at 1.72 s triggered f2 00. No further audio. The local HID log contains 72 packets, all 80 bytes with B8 TOC, decoded directly by libopus to 1.44 s mono 16 kHz PCM16 in recordings/test.wav. Nominal 32 kb/s. Median arrival gap 19.93 ms, maximum 39.98 ms. No visible sequence number. Timing alone cannot quantify loss or acoustic latency. FFmpeg decoded 23040 samples, mean -32.4 dBFS, peak -18.7 dBFS. The speaker listened back, recognized their voice and reported good sound quality.
- 15:54:45 Stopped listeners after release. Device remained connected. No pairing, firmware or hardware changes.

Push-to-talk demonstrated with host assistance. Continuous or host-only activation, reconnection, local buffering, endurance and standby current remain untested. Next, repeat with one second of lead-in after pressing, timed phrases and a longer hold. Measure gaps and check the start and end by ear before judging wearable suitability. Do not infer a battery lifetime from one percentage reading.

## 16:10–16:13 · Can we let go of the button?

The kernel accepted EVIOCGRAB on the Toshiba keyboard interface. The desktop user reported no Search window. The first reported press left no trace in hidraw, so we subscribed to BlueZ notifications as well. Right and a second mic press came through both paths.

- With no button press, a 4.009 s F2 enable window produced zero F0 reports.
- With a 3.301 s physical press, the first audio arrived 301 ms after enable. All 151 packets matched byte for byte between BlueZ and hidraw. They decoded to 3.02 s of audio. Median gap 20 ms, longest 40.96 ms.
- We deliberately kept F2 enabled for another second. The final packet arrived just before release. Zero packets followed release. The reader reset the latch after its stall timer fired.

So the simple latch experiment failed on this firmware. We haven't ruled out a different command. The blue LED alone isn't a reliable indication of audio at the host.

## 16:13–16:15 · Long press and reconnect

The first long hold yielded 2,240 decodable packets (44.80 s). Median gap 20 ms, max 78.82 ms, three gaps above 50 ms. All 2,233 packets seen by the comparison listener matched the HID stream in order. HID went quiet 122 ms after the D-Bus comparison script exited. The operator released the button but hidraw never saw the release. This run can't establish a firmware cutoff. Avoid overlapping the GATT probe with the reader.

We disconnected just the Toshiba through bluetoothctl, requested a connection again and prompted the user to wake it. The kernel allocated a new HID instance. With --reconnect the reader detected the loss, reacquired the keyboard grab on the new instance and opened a fresh capture. The next press gave 127 decodable packets (2.54 s) and a release event. This verifies reader recovery after BlueZ reconnects. Spontaneous recovery after sleep or range loss still needs a field test.

## 16:16 · One minute, hidraw alone

A 61.102 s hold yielded 3,041 valid Opus packets and 60.82 s of 16 kHz mono audio. First packet at 301.1 ms. Median gap 20 ms. Two gaps above 50 ms, max 80.01 ms. Release and the host stop write both appeared in the log. The packet count fits the elapsed time after startup. There is no independent sequence counter to prove zero loss.

This rules out a fixed 45 s cutoff. The previous listener shutdown is a suspect, not a proven cause.

The BlueZ gauge read 35% throughout the clean minute. Across the broader session it moved from 39% to 37%, briefly back to 38% after reconnect, then to 35%. These were partially used cells. A runtime estimate needs a longer discharge test with measured duty cycle.

## Desktop input and speech

A synthetic 500 Hz signal went through Opus, the live decoder and PipeWire. A separate parec client captured the tone followed by silence from Firemic. The desktop default input stayed unchanged. The one-minute take still decodes byte-for-byte identically after sharing the decoder between live and file modes.

Vosk 0.3.45 with the small English US 0.15 model correctly transcribed a short recorded test phrase offline. This was a replay of a real HID log. A live button-to-app test is still pending.
