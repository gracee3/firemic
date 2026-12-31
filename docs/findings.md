# 2026-12-31

- 15:51:58 AR paired, bonded, connected and services resolved. Battery 42%. Firmware string 52503601. Nine services, 35 characteristics and 23 descriptors exposed by BlueZ. See [protocol](protocol.md) and private captures/inventory.txt. btmon lacked monitor permission. Wireshark and tshark were absent. Saved application reports, not link-layer traces.
- 15:53:15 Right yielded 4f0000 then zero. Mic tap (~99 ms) and hold (~4.94 s) yielded 21020000 then zero on 0061. No F0 stream during passive presses.
- 15:53–15:54 BlueZ accepted notification subscriptions but denied the F2 write with NotAuthorized. Overlapping listeners saw repeated events. Use only hid.py for subsequent recording.
- 15:54:32 Direct hidraw received ID 02 usage 0221. Writing f2 01 yielded F0 after 301 ms. Release at 1.72 s triggered f2 00. No further audio. The local HID log contains 72 packets, all 80 bytes with B8 TOC, decoded directly by libopus to 1.44 s mono 16 kHz PCM16 in recordings/test.wav. Nominal 32 kb/s. Median arrival gap 19.93 ms, maximum 39.98 ms. No visible sequence number. Timing alone cannot quantify loss or acoustic latency. FFmpeg decoded 23040 samples, mean -32.4 dBFS, peak -18.7 dBFS. The speaker listened back, recognized their voice and reported good sound quality.
- 15:54:45 Stopped listeners after release. Device remained connected. No pairing, firmware or hardware changes.

Push-to-talk demonstrated with host assistance. Continuous or host-only activation, reconnection, local buffering, endurance and standby current remain untested. Next, repeat with one second of lead-in after pressing, timed phrases and a longer hold. Measure gaps and check the start and end by ear before judging wearable suitability. Do not infer a battery lifetime from one percentage reading.
