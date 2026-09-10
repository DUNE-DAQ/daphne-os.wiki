# DAPHNE-015: management Ethernet telemetry

Current server **eecff61** retains this feature; see the
[current runtime and handoff](DAPHNE-015-qualified-server-runtime).
The bffea24 record below describes its original qualification.

**Deployed and live-tested:** server `bffea24` on
`fix/server-v05-register-coverage`. Firmware stays `3f17f1b`, ABI 2.0.

Workbook I071–I084: carrier, operational state, speed, duplex, MTU, RX/TX
bytes/packets/errors/drops and carrier-change count. These describe the
management Ethernet port, **not Hermes**. Missing values stay unavailable.

The health fix matters because Linux's “running” flag can mean “unknown”.
The new checklist requires measured carrier-up plus operational-up. It still
does not promise remote reachability or data delivery.

Verified: **27 host + 27 native ARM C++ suites**, **144 Python tests** with both
bindings, two standalone native acquisitions and live RPC of all 14 fields. Board readings:
**1 Gb/s, full duplex, MTU 1500**, carrier present. Network/private-file hashes,
running executables, boot and service instances/restarts remained unchanged
during standalone qualification. Deployment subsequently replaced only the
stopped server binary; the normal restart reloaded the same firmware.
No network-setting write occurred.

Full zero-BIAS configuration/bookkeeping, both AFE orders, five-AFE alignment,
all 40 spybuffer channels and six telemetry suites pass. The first post-reload,
pre-FE policy guard failed; full zero-BIAS Configure restored the expected policy
and the unchanged guard passed. Final BIAS/BIASCTRL are zero, generator enable 1,
current selectors 0/0. Zero automatic restarts during qualification.
Health remains **11 PASS / 1 external-timing FAIL / 3 UNKNOWN**, not overall OK.

Read-only standalone check, with the matching probe binary:

```bash
sudo env LD_LIBRARY_PATH=/usr/lib/daphne-server \
  /path/to/management_link_probe /etc/daphne-identity.pb
```

It checks the existing private management baseline and prints **link-only
protobuf hex in JSON**, not MAC/IP values. The native test directory is retained
at `/tmp/daphne-link-native.XX9k4SmX` on the board; it is not a deploy bundle.

For this deployed server, add `--require-link-status` to the existing
`verify_board_identity.py` command. Updated health verification likewise needs
the new server; neither should be treated as an old-runtime regression client.

The complete runtime passes native packaged-library loader/CLI smoke, actual
staging and **124 packaging tests**. Image pin and owner-only ONL handoff are
updated: `$HOME/daphne015-server-runtime-bffea24`. Run its
`sha256sum --check --strict SHA256SUMS`; read `README.md` before reuse.
See [runtime contents and limitations](DAPHNE-015-qualified-server-runtime).
No firmware rebuild was needed for these Linux fields. Separate timing/parser
firmware still needs Cooper synthesis/routing and live qualification.

Detailed report in the working checkout: `docs/management-link-verification.md`.
See [building the server and clients](Building-daphne-server-and-clients).
