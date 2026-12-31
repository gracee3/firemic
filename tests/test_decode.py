import ctypes as c
import json
import tempfile
import unittest
import wave
from pathlib import Path

from scripts.decode import decode


class TestOpus(unittest.TestCase):
    def test_roundtrip(self):
        lib = c.CDLL("libopus.so.0")
        lib.opus_encoder_create.restype = c.c_void_p
        enc = c.c_void_p(lib.opus_encoder_create(16000, 1, 2051, None))
        self.assertTrue(enc)
        try:
            self.assertEqual(lib.opus_encoder_ctl(enc, 4002, 32000), 0)
            self.assertEqual(lib.opus_encoder_ctl(enc, 4006, 0), 0)
            buf = c.create_string_buffer(80)
            self.assertEqual(
                lib.opus_encode(enc, (c.c_short * 320)(), 320, buf, 80), 80
            )
        finally:
            lib.opus_encoder_destroy(enc)
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "log"
            dest = Path(d) / "test.wav"
            src.write_text(json.dumps([0, 0, "char0065", buf.raw.hex()]))
            decode(src, dest)
            with wave.open(str(dest)) as w:
                self.assertEqual((w.getnframes(), w.getframerate()), (320, 16000))
            src.write_text("")
            with self.assertRaises(ValueError):
                decode(src, dest)
