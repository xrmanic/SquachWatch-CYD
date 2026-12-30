import pathlib
import struct
import tempfile
import unittest
import tenstar_ota_preflight as p


def table(parts):
    return b"".join(struct.pack("<HBBII16sI", 0x50AA, t, s, o, n, k.encode(), 0)
                    for k, (t,s,o,n) in parts.items()) + b"\xff"*32


class PreflightTests(unittest.TestCase):
    def test_expected_table(self):
        self.assertEqual(p.validate_table(table(p.EXPECTED)), p.EXPECTED)
    def test_previous_single_slot_layout_rejected(self):
        old = dict(p.EXPECTED)
        old.pop("updater")
        old["app0"] = (0, 0x10, 0x10000, 0x300000)
        with self.assertRaises(ValueError):
            p.validate_table(table(old))
    def test_reject_wrong_chip_and_oversize(self):
        with tempfile.TemporaryDirectory() as d:
            f=pathlib.Path(d)/"test.bin"
            raw=bytearray(128)
            raw[0]=0xe9
            f.write_bytes(raw)
            with self.assertRaises(ValueError):
                p.check_image(f,128)
            raw[12]=9
            f.write_bytes(raw)
            p.check_image(f,128)
            with self.assertRaises(ValueError):
                p.check_image(f,127)


if __name__ == "__main__":
    unittest.main()
