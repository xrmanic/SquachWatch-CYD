# TENSTAR HTTPS transport — development
The TENSTAR-only transport now targets the fork's fixed raw GitHub HTTPS
endpoint (a dedicated `tenstar-ota-releases` asset branch, not yet published).
The application and recovery updater use hostname-verified TLS, public CA
roots, a bounded time-sync attempt and no insecure fallback. Redirects are
rejected. Other board targets retain the previous transport.

The native GitHub Release page can still be used for people to download
tested firmware; the dedicated asset branch is intended to serve predictable
file paths without the redirects used by GitHub release downloads. There is
no published asset branch yet, so the firmware will not find updates.

This transport is a compile-stage candidate. It has not established a real
connection on TENSTAR hardware. Actual certificate chain, heap and flash
usage, timeout behavior, and recovery must be verified. Production signing
key provisioning and an opt-in unattended installation flow remain undone.
The existing UPDATE CHECK should only report updates; it must not be
silently converted into auto-install. No flashable artifact is provided.
