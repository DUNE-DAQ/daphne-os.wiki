# DAPHNE-015: management Ethernet telemetry

**Native-tested, not yet deployed in the server.** Current runtime stays
`3f636f4`; new source is `bffea24` on `fix/server-v05-register-coverage`.

Workbook I071–I084: carrier, operational state, speed, duplex, MTU, RX/TX
bytes/packets/errors/drops and carrier-change count. These describe the
management Ethernet port, **not Hermes**. Missing values stay unavailable.

The health fix matters because Linux's “running” flag can mean “unknown”.
The new checklist requires measured carrier-up plus operational-up. It still
does not promise remote reachability or data delivery.

Verified: **27 host + 27 native ARM C++ suites**, **144 Python tests** with both
bindings, and two native board acquisitions of all 14 fields. Board readings:
**1 Gb/s, full duplex, MTU 1500**, carrier present. Network/private-file hashes,
running executables, boot and service instances/restarts remained unchanged.
No service restart, firmware reload or network-setting write occurred.

Read-only standalone check, with the matching probe binary:

```bash
sudo env LD_LIBRARY_PATH=/usr/lib/daphne-server \
  /path/to/management_link_probe /etc/daphne-identity.pb
```

It checks the existing private management baseline and prints **link-only
protobuf hex in JSON**, not MAC/IP values. The native test directory is retained
at `/tmp/daphne-link-native.XX9k4SmX` on the board; it is not a deploy bundle.

After the new server is deployed, add `--require-link-status` to the existing
`verify_board_identity.py` command. Updated health verification likewise needs
the new server; neither should be treated as an old-runtime regression client.

Next: clean runtime packaging, guarded deployment and full zero-BIAS regression,
then update the ONL handoff/image pin. No firmware rebuild is needed for these
Linux fields. The separate timing-diagnostics firmware still awaits Cooper.

Detailed report in the working checkout: `docs/management-link-verification.md`.
See [building the server and clients](Building-daphne-server-and-clients).
