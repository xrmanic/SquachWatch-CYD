import json
import pathlib
import tempfile
import unittest
import tenstar_release_pack as p


class PackTests(unittest.TestCase):
    def test_signed_asset_pack_and_rejections(self):
        with tempfile.TemporaryDirectory() as directory:
            work = pathlib.Path(directory)
            key = work / "temporary-test-key.pem"
            key.write_bytes(p.openssl("ecparam", "-name", "prime256v1", "-genkey", "-noout"))
            pub = p.openssl("ec", "-in", str(key), "-pubout", "-outform", "DER")[-65:]
            header = work / "test.h"
            header.write_text("#define OTA_PUBKEY_IS_TEST 0\nstatic const unsigned char OTA_PUBKEY_POINT[65] = {" +
                              ", ".join(f"0x{x:02x}" for x in pub) + "};\n")
            image = work / "synthetic.bin"
            data = bytearray(256)
            data[0] = 0xE9
            data[12] = 9
            data[32:46] = b"SQWVER:v1.2.3;"
            marker = b"SQWBOARD:tenstar-s3;"
            data[64:64+len(marker)] = marker
            image.write_bytes(data)
            target = work / "out"
            p.pack(image, "v1.2.3", key, header, target)
            doc = json.loads((target / "manifest-tenstar-s3.json").read_text())
            self.assertEqual(doc["board"], p.ENV)
            self.assertEqual(doc["firmware_size"], len(data))
            self.assertTrue((target / doc["signature"]).exists())
            wrong_board = work / "wrong-board.bin"
            wrong_board.write_bytes(data.replace(marker, b"X" * len(marker)))
            with self.assertRaises(ValueError):
                p.pack(wrong_board, "v1.2.3", key, header, work / "wrong-board")
            with self.assertRaises(ValueError):
                p.pack(image, "v1.2.4", key, header, work / "bad-version")
            other = work / "other.pem"
            other.write_bytes(p.openssl("ecparam", "-name", "prime256v1", "-genkey", "-noout"))
            with self.assertRaises(ValueError):
                p.pack(image, "v1.2.3", other, header, work / "wrong-key")
            header.write_text(header.read_text().replace("IS_TEST 0", "IS_TEST 1"))
            with self.assertRaises(ValueError):
                p.pack(image, "v1.2.3", key, header, work / "test-key")
    def test_bad_chip_and_merged(self):
        with self.assertRaises(ValueError):
            p.validate_image(bytes(128), "v1.2.3")
        data = bytearray(0x9000)
        data[0] = 0xE9
        data[12] = 9
        data[0x8000:0x8002] = b"\xaa\x50"
        with self.assertRaises(ValueError):
            p.validate_image(data, "v1.2.3")


if __name__ == "__main__":
    unittest.main()
