# BlueZ observations

Paths use BlueZ object suffixes. The HID map at char0055 matched the kernel descriptor. Report references read from 2908 are ID then type (01 input, 02 output, 03 feature). GATT payloads omit the report ID.

|Characteristic|ID|Bytes|Role|
|---|---|---|---|
|005d|01|3|Keyboard|
|0061|02|4|Two little-endian consumer usages|
|0065|f0|80|Opus audio input|
|0069|f1|3|Input|
|006d|f2|1|Output|
|0070|f3|10|Output|
|0073|cc|unknown|Feature reference absent from report map|
|0076|ef|3|Input|
|0041|03|1|Battery|

[Related implementation](https://github.com/justanotheruseer/fire-remote-client) suggests sending 01 to F2 after usage 0221 and 00 on release. We confirmed F0 carries 80-byte Opus packets beginning B8 at 20 ms each, yielding 32 kb/s and 320 samples per packet at 16 kHz mono. No separate sequence field assumed. Arrival gaps include scheduling and pauses between presses.

## Inventory

Cached values omitted. Paths and flags from GetManagedObjects follow.

    service0001 00001801-0000-1000-8000-00805f9b34fb
    service0014 00001800-0000-1000-8000-00805f9b34fb
    service0014/char0015 00002a00-0000-1000-8000-00805f9b34fb read
    service0014/char0017 00002a01-0000-1000-8000-00805f9b34fb read
    service0014/char0019 00002a04-0000-1000-8000-00805f9b34fb read
    service0028 0000180a-0000-1000-8000-00805f9b34fb
    service0028/char0029 00002a50-0000-1000-8000-00805f9b34fb read
    service0028/char002b 00002a29-0000-1000-8000-00805f9b34fb read
    service0028/char002d 00002a28-0000-1000-8000-00805f9b34fb read
    service0028/char002f 00002a27-0000-1000-8000-00805f9b34fb read
    service0028/char0031 00002a26-0000-1000-8000-00805f9b34fb read
    service0028/char0033 00002a25-0000-1000-8000-00805f9b34fb read
    service0028/char0035 00002a24-0000-1000-8000-00805f9b34fb read
    service0028/char0037 00002a23-0000-1000-8000-00805f9b34fb read
    service0040 0000180f-0000-1000-8000-00805f9b34fb
    service0040/char0041 00002a19-0000-1000-8000-00805f9b34fb read,notify
    service0040/char0041/desc0043 00002902-0000-1000-8000-00805f9b34fb
    service0040/char0041/desc0044 00002908-0000-1000-8000-00805f9b34fb
    service004a 00001813-0000-1000-8000-00805f9b34fb
    service004a/char004b 00002a4f-0000-1000-8000-00805f9b34fb write-without-response
    service004f 00001812-0000-1000-8000-00805f9b34fb
    service004f/char0051 00002a4c-0000-1000-8000-00805f9b34fb write-without-response
    service004f/char0053 00002a4a-0000-1000-8000-00805f9b34fb read
    service004f/char0055 00002a4b-0000-1000-8000-00805f9b34fb read
    service004f/char0055/desc0057 00002907-0000-1000-8000-00805f9b34fb
    service004f/char005d 00002a4d-0000-1000-8000-00805f9b34fb read,notify
    service004f/char005d/desc005f 00002902-0000-1000-8000-00805f9b34fb
    service004f/char005d/desc0060 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0061 00002a4d-0000-1000-8000-00805f9b34fb read,notify
    service004f/char0061/desc0063 00002902-0000-1000-8000-00805f9b34fb
    service004f/char0061/desc0064 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0065 00002a4d-0000-1000-8000-00805f9b34fb read,notify
    service004f/char0065/desc0067 00002902-0000-1000-8000-00805f9b34fb
    service004f/char0065/desc0068 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0069 00002a4d-0000-1000-8000-00805f9b34fb read,notify
    service004f/char0069/desc006b 00002902-0000-1000-8000-00805f9b34fb
    service004f/char0069/desc006c 00002908-0000-1000-8000-00805f9b34fb
    service004f/char006d 00002a4d-0000-1000-8000-00805f9b34fb read,write
    service004f/char006d/desc006f 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0070 00002a4d-0000-1000-8000-00805f9b34fb read,write
    service004f/char0070/desc0072 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0073 00002a4d-0000-1000-8000-00805f9b34fb read,write
    service004f/char0073/desc0075 00002908-0000-1000-8000-00805f9b34fb
    service004f/char0076 00002a4d-0000-1000-8000-00805f9b34fb read,notify
    service004f/char0076/desc0078 00002902-0000-1000-8000-00805f9b34fb
    service004f/char0076/desc0079 00002908-0000-1000-8000-00805f9b34fb
    servicefca2 fe151500-5e8d-11e6-8b77-86f30ca893d3
    servicefca2/charfca3 fe151501-5e8d-11e6-8b77-86f30ca893d3 read,write,indicate
    servicefca2/charfca3/descfca5 00002902-0000-1000-8000-00805f9b34fb
    servicefca2/charfca6 fe151502-5e8d-11e6-8b77-86f30ca893d3 read,write
    servicefca2/charfca8 fe151503-5e8d-11e6-8b77-86f30ca893d3 read,write,indicate
    servicefca2/charfca8/descfcaa 00002902-0000-1000-8000-00805f9b34fb
    servicefca2/charfcab fe151504-5e8d-11e6-8b77-86f30ca893d3 read
    servicefda2 5de20000-5e8d-11e6-8b77-86f30ca893d3
    servicefda2/charfda3 5de24a17-5e8d-11e6-8b77-86f30ca893d3 write
    servicefda2/charfda5 5dd24a18-5e8d-11e6-8b77-86f30ca893d3 notify
    servicefda2/charfda5/descfda7 00002902-0000-1000-8000-00805f9b34fb
    servicefda2/charfda8 5de24a19-5e8d-11e6-8b77-86f30ca893d3 read,notify
    servicefda2/charfda8/descfdaa 00002902-0000-1000-8000-00805f9b34fb
    servicefe02 cfbfa000-762c-4912-a043-20e3ecde0a2d
    servicefe02/charfe03 cfbfa001-762c-4912-a043-20e3ecde0a2d write,notify
    servicefe02/charfe03/descfe05 00002902-0000-1000-8000-00805f9b34fb
    servicefe02/charfe06 cfbfa003-762c-4912-a043-20e3ecde0a2d write
    servicefe02/charfe08 cfbfa002-762c-4912-a043-20e3ecde0a2d write-without-response,notify
    servicefe02/charfe08/descfe0a 00002902-0000-1000-8000-00805f9b34fb
    servicefe02/charfe0b cfbfa004-762c-4912-a043-20e3ecde0a2d write-without-response,notify
    servicefe02/charfe0b/descfe0d 00002902-0000-1000-8000-00805f9b34fb

## Can we drive the blue LED?

The Toshiba flashed blue during a mic press. There's no standard LED output in its HID map and it didn't register a Linux LED device here. That leaves room for a vendor command or a light driven entirely by the remote.

We read these four characteristics at idle with BlueZ ReadValue. No output was written.

|Report|Idle bytes|What we know|
|---|---|---|
|F3|00 00 00 00 00 00 00 00 00 00|Ten-byte output. Function unknown.|
|CC|00|The report reference says feature. The report map doesn't list it.|
|F1|00 00 00|Three-byte input.|
|EF|00 00 00 00|Four bytes on read, three bytes in the map. Check an actual notification before picking a layout.|

An idle read could be a placeholder. Nothing here ties F3 to the LED. A useful next trace would pair an observed LED change with a specific output report from a supported host. Compare button press, listening, release and error states. Keep captures local and publish only the redacted report structure. Don't guess writes to F3 or the vendor services.

To repeat the read on this model, set ADDR to the paired device address and check the adapter and paths against enumerate.py first.

```bash
for id in 0070 0073 0069 0076; do
  busctl --system call org.bluez "/org/bluez/hci0/dev_${ADDR//:/_}/service004f/char$id" \
    org.bluez.GattCharacteristic1 ReadValue 'a{sv}' 0
done
```
