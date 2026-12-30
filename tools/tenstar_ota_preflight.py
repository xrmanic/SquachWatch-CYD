"""Validate TENSTAR 4 MB migration build products; never writes a device."""
import argparse
import pathlib
import struct

FLASH_SIZE = 0x400000
EXPECTED = {
    "nvs": (1, 2, 0x9000, 0x5000),
    "otadata": (1, 0, 0xE000, 0x2000),
    "updater": (0, 0, 0x10000, 0x100000),
    "app0": (0, 0x10, 0x110000, 0x2C0000),
    "coredump": (1, 3, 0x3F0000, 0x10000),
}


def validate_table(data):
    actual = {}
    for offset in range(0, min(len(data), 0xC00), 32):
        if offset + 32 > len(data):
            raise ValueError("truncated partition entry")
        magic, typ, sub, start, size, label, flags = struct.unpack_from(
            "<HBBII16sI", data, offset
        )
        if magic in (0xFFFF, 0xEBEB):
            break
        if magic != 0x50AA or not size or start + size > FLASH_SIZE:
            raise ValueError("invalid partition entry")
        name = label.rstrip(b"\0").decode("ascii")
        if name in actual or flags:
            raise ValueError("unexpected duplicate or flagged partition")
        actual[name] = (typ, sub, start, size)
    if actual != EXPECTED:
        raise ValueError(f"unexpected layout: {actual}")
    return actual


def check_image(path, limit):
    data = pathlib.Path(path).read_bytes()
    if len(data) < 24 or data[0] != 0xE9 or int.from_bytes(data[12:14], "little") != 9:
        raise ValueError(f"{path}: not an ESP32-S3 image")
    if len(data) > limit:
        raise ValueError(f"{path}: {len(data)} bytes exceeds {limit} byte slot")
    print(f"{path}: {len(data):,} bytes / {limit:,}; {limit-len(data):,} free")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("app_table")
    p.add_argument("updater_table")
    p.add_argument("app")
    p.add_argument("updater")
    a = p.parse_args()
    for path in [a.app_table, a.updater_table]:
        validate_table(pathlib.Path(path).read_bytes())
    check_image(a.app, EXPECTED["app0"][3])
    check_image(a.updater, EXPECTED["updater"][3])
    print("Layout and size preflight PASS (not a hardware or OTA test)")


if __name__ == "__main__":
    main()
