# TENSTAR S3 V8 — OTA preflight (not a release)

This branch is isolated from V7. Do not flash its builds. This stage changes the
partition layout for a size/compatibility build only. The existing updater is not
yet configured for this fork, and its upstream signing public key and HTTP
transport must not be used as a substitute for a verified fork-specific updater.

## Observed V7 hardware and layout
* ESP32-S3, 4 MB flash, 2 MB quad PSRAM, DIO flash at 80 MHz.
* V7 merged image: 2,319,072 bytes, app0 starts at 0x10000; single 3 MB app slot.
* Conventional two-slot 1.875 MiB OTA cannot fit the V7 application.
* Candidate: upstream's 1 MiB recovery updater + 2.75 MiB app0.
* NVS, otadata and coredump locations unchanged. SPIFFS removed; back up device
  data before any migration and verify no needed files live there.

## Gate 1: size / layout
The preflight job builds the app and updater separately, verifies both are
ESP32-S3 images, and checks the generated partition tables and sizes.
Passing this gate is not an OTA test or permission to flash.

## Remaining release gates
1. Test actual updater/app boot and recovery over USB on a spare TENSTAR.
2. Implement authenticated HTTPS to a fixed HTTPS release endpoint with strict
   board matching, bounded response sizes/timeouts, and no insecure TLS fallback.
3. Establish a fork-specific signing key; keep the private key out of Git and
   build logs. Use a trusted signing environment; reject missing/invalid signatures.
4. Check that an update is newer and explicitly compatible before installation;
   default auto-install off, with manual opt-in in settings. Never initiate an
   update during an active task or on unstable power.
5. Validate interrupted downloads, stale releases, wrong-board images, lost power,
   recovery boot, and settings preservation. An overwritten app cannot roll back
   to the old application in this layout; the updater is the recovery path.
6. Publish a tested USB migration release and then a signed application-only OTA
   release to the fork. Keep V7 USB recovery available.

No stable firmware or public release is changed in this preflight.
