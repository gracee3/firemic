import unittest
from unittest.mock import patch

from scripts import reader
from scripts.stats import summarize

PRESS = bytes.fromhex("0221020000")
UP = bytes.fromhex("0200000000")


class Reader(unittest.TestCase):
    def exercise(self, mode, reports):
        with (
            patch.object(reader.fcntl, "ioctl") as grab,
            patch.object(reader.select, "select", return_value=([3], [], [])),
            patch.object(reader.os, "read", side_effect=reports + [b""]),
            patch.object(reader.os, "write", return_value=2) as write,
            patch.object(reader, "emit"),
        ):
            with self.assertRaises(OSError):
                reader.run(3, [4], mode, 10)
            grab.assert_called_once_with(4, 0x40044590, 1)
            return [c.args[1].hex() for c in write.call_args_list]

    def test_hold(self):
        self.assertEqual(
            self.exercise("hold", [PRESS, PRESS, UP, PRESS, UP]), ["f201", "f200"] * 2
        )

    def test_latch(self):
        self.assertEqual(
            self.exercise("latch", [PRESS, PRESS, UP, PRESS, UP]), ["f201", "f200"]
        )

    def test_host_cleanup(self):
        self.assertEqual(self.exercise("host", []), ["f201", "f200"])

    def test_stats(self):
        rows = [
            (0, 0, "F2", "True"),
            (0, 100000000, "char0061", "00000000"),
            (0, 120000000, "char0065", "b8" + "00" * 79),
            (0, 200000000, "F2", "False"),
        ]
        (result,) = summarize(rows)
        self.assertEqual(result["packets_after_release"], 1)
        self.assertEqual(result["audio_seconds"], 0.02)


class Reconnect(unittest.TestCase):
    def test_wait_then_reopen(self):
        import tempfile
        from contextlib import chdir
        from types import SimpleNamespace

        from scripts import hid

        with (
            tempfile.TemporaryDirectory() as tmp,
            chdir(tmp),
            patch.object(hid.os, "getuid", return_value=1000),
            patch.object(hid.os, "umask"),
            patch("sys.argv", ["hid.py", "dummy", "--reconnect"]),
            patch.object(hid, "connected", side_effect=[True, None, True]),
            patch.object(hid.time, "sleep"),
            patch.object(
                hid.subprocess,
                "run",
                side_effect=[
                    SimpleNamespace(returncode=75),
                    SimpleNamespace(returncode=0),
                ],
            ) as run,
        ):
            hid.main()
            self.assertEqual(run.call_count, 2)
            self.assertEqual(run.call_args_list[0].args, run.call_args_list[1].args)
            self.assertEqual(len(list(hid.Path("captures").glob("*.jsonl"))), 2)
