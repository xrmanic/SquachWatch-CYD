"""Prepare a signed, board-specific OTA asset set offline. Does not publish or flash."""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import tempfile

ENV = "tenstar-s3"
LIMIT = 0x2C0000
VERSION = re.compile(r"v[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}")


def openssl(*args):
    return subprocess.run(["openssl", *args], check=True, stdout=subprocess.PIPE).stdout


def validate_image(data, version):
    if not VERSION.fullmatch(version):
        raise ValueError("use a stable firmware version vMAJOR.MINOR.PATCH")
    if len(data) < 24 or data[0] != 0xE9 or int.from_bytes(data[12:14], "little") != 9:
        raise ValueError("not an ESP32-S3 app image")
    if len(data) > LIMIT:
        raise ValueError("firmware exceeds the TENSTAR application slot")
    # Reject merged flash images (bootloader at zero, partition table at 0x8000).
    if data[0x8000:0x8002] == b"\xaa\x50":
        raise ValueError("merged USB firmware is not an OTA app image")
    if b"SQWBOARD:" + ENV.encode("ascii") + b";" not in data:
        raise ValueError("app image does not carry the TENSTAR application board marker")
    if b"SQWVER:" + version.encode("ascii") + b";" not in data:
        raise ValueError("app image's embedded version does not match release version")


def point_from_header(path):
    header = pathlib.Path(path).read_text(encoding="utf-8")
    if not re.search(r"^#define\s+OTA_PUBKEY_IS_TEST\s+0\s*$", header, flags=re.M):
        raise ValueError("refusing test signing-key header")
    match = re.search(r"OTA_PUBKEY_POINT\s*\[65\]\s*=\s*\{([^}]+)\}", header, re.S)
    if not match:
        raise ValueError("missing public key point")
    point = bytes(int(x, 16) for x in re.findall(r"0x([0-9A-Fa-f]{2})\b", match[1]))
    if len(point) != 65 or point[0] != 4:
        raise ValueError("invalid uncompressed P-256 public key point")
    return point


def pack(image_path, version, key, pub_header, out_dir):
    data = pathlib.Path(image_path).read_bytes()
    validate_image(data, version)
    point = point_from_header(pub_header)
    # openssl ec checks that the key is an EC private key; the exact DER prefix
    # also establishes an uncompressed prime256v1 SubjectPublicKeyInfo.
    der = openssl("ec", "-in", str(key), "-pubout", "-outform", "DER")
    p256_prefix = bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200")
    if der != p256_prefix + point:
        raise ValueError("private key does not match the compiled P-256 public key")
    out_dir = pathlib.Path(out_dir)
    if out_dir.exists():
        raise FileExistsError("choose a new empty output path")
    with tempfile.TemporaryDirectory() as directory:
        work = pathlib.Path(directory)
        msg = work / "message"
        pub = work / "pub.pem"
        sig = work / "signature"
        msg.write_bytes(b"SQWOTA1\n" + ENV.encode() + b"\n" + data)
        pub.write_bytes(openssl("ec", "-in", str(key), "-pubout"))
        openssl("dgst", "-sha256", "-sign", str(key), "-out", str(sig), str(msg))
        openssl("dgst", "-sha256", "-verify", str(pub), "-signature", str(sig), str(msg))
        signature = sig.read_bytes()
        if not 8 <= len(signature) < 80:
            raise ValueError("invalid signature size")
        manifest = {
            "version": version,
            "board": ENV,
            "release_name": f"TENSTAR {version}",
            "firmware_size": len(data),
            "firmware_sha256": hashlib.sha256(data).hexdigest(),
            "firmware": ENV + "-firmware.bin",
            "signature": ENV + "-firmware.sig",
        }
        out_dir.mkdir(parents=True)
        (out_dir / manifest["firmware"]).write_bytes(data)
        (out_dir / manifest["signature"]).write_bytes(signature)
        (out_dir / f"manifest-{ENV}.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared verified signed assets in {out_dir}; no release published.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=pathlib.Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--key", required=True, type=pathlib.Path)
    parser.add_argument("--pub-header", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    pack(args.image, args.version, args.key, args.pub_header, args.output)
