# TENSTAR OTA release signing (development only)

The existing signing scheme binds the image to the PlatformIO build name.
The new release packer also requires the TENSTAR application marker embedded
in the built image and the exact stable version marker, refuses merged images,
checks the size, and cryptographically verifies the signature against the key
compiled into the firmware.

Run local tests:
`python -m unittest discover -s tools -p 'test_tenstar*.py'`

When the HTTPS firmware transport and actual-device recovery tests are complete,
build from the intended stable version, use the **application-only** firmware,
and prepare the signed asset set offline using `tools/tenstar_release_pack.py`.
Keep the private signing key outside the repository; never upload it as a
release asset or paste it into chat. The packer requires a matching public
header for the actual TENSTAR firmware build. It does not publish any assets or
modify a connected device.

A fork-specific production key has not been provisioned yet. The upstream
signing key is not ours to use. Do not publish or install any candidate until
the fork-specific public key, trusted download endpoint and recovery are tested.
