# DAPHNE-015: identity assignments and live readback

Deployed server **`0150b66`**; firmware **`0x03F17F1B`** unchanged. No OS flash
or Vivado/Lab needed. [The correct CERN configuration](DAPHNE-015-identity-configuration-source)
supplies crate **4**, slot **1**, detector **8**, management IPv4 and one Hermes
MAC/IP assignment. Private network values are not published here.

## What is assigned, and what is actually read?

| Value | Meaning |
| --- | --- |
| Crate/slot/detector | Explicit database assignment with source hashes; not FPGA/packet-header readback |
| Management IPv4 | Database assignment, separately compared with live Linux IPv4/prefix and the protected host baseline |
| Management MAC | Live readback and protected `.link` baseline; database assignment still unavailable |
| Timing address | Actual control-register bits 15:0, with explicit presence even for zero; approved database assignment still unavailable |
| Hermes MAC/IP | One assigned interface; additional interfaces, physical SFP mapping and live transmitter readback are not inferred |

The old crate/slot/detector offsets overlap current FPGA controls. They remain
unsupported as hardware readback, not silently repurposed as identity registers.
An identity match does not establish healthy optics, timing or FPGA operation.

## Protocol

Request **324** / response **325** now includes `board_identity`. Default
identity status contains hashes and a binding result, without private values.
Set `include_identity_details=true` (request field 6) for the separate
assignments, baseline and live observations. Check `binding_state`, optional
presence and observation quality; request success alone does not mean healthy.

This flag is **not authentication**. Use the approved access-controlled transport.
No network, clock, analog or packet-header settings are applied by this feature.

The root-owned, mode-0600 `/etc/daphne-identity.pb` is selected by:

```ini
[Service]
Environment=DAPHNE_IDENTITY_FILE=/etc/daphne-identity.pb
```

This is in `daphne.service.d/70-identity.conf`. Equivalent CLI: `--identity-file`.
Invalid/private-file errors return 78 before hardware initialization. Loading
is once per process, not live database polling. Hashes identify bytes; they do
not authenticate the physical board or prove which DAQ session is active.

## Verify using the ONL home bundle

`daphne015-identity-0150b66.tgz` contains ARM server/tests/probe, matching Python
bindings, committed source/docs (`fa5d83f`), exact commands and private evidence.
**Keep the archive private.** Its raw OKS evidence includes analog settings that
must not be applied; the identity builder extracts metadata only.

From the directory containing the extracted bundle:

```bash
sha256sum -c daphne015-identity-0150b66/SHA256SUMS
```

From inside the bundle, using the approved localhost SSH forward and a client
environment with pyzmq 26.4.0 / protobuf 6.30.1:

```bash
python source/daphne-server/scripts/verify_board_identity.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir protobuf \
  --identity-file candidate/daphne015-identity.pb \
  --expected-build-id 0x03F17F1B
```

The five-exchange check compares exact assignments/provenance, two fresh live
observations, default redaction, timing-address decoding and unchanged FE/process
bookkeeping. It prints only redacted results. The README also provides commands
to reproduce the private artifact from the included source evidence; reproduced
bytes matched the deployed artifact exactly. See [the build guide](Building-daphne-server-and-clients).

Do not blindly reinstall: this executable/artifact is already deployed. The
commands retain old-binary and absent-file guards. Replacement was performed
with the old server stopped; staging-owner and stop-guard records are preserved.

## Qualification and remaining work

**19 native / 19 ARM C++ suites and 82 Python tests passed**, plus live identity,
153-exchange all-channel waveforms, 93-exchange ADC, five-exchange SFP and
11-exchange telemetry/rejection checks. All five AFEs aligned. Final bookkeeping
remained valid; muxes returned to zero and no automatic restarts occurred.

The approved live MAC/IP/gateway and all eight protected-file hashes matched.
BIAS/BIASCTRL remain zero; offset 2200/x1, trim zero, VGAIN 1700 and existing
enable policy preserved. SFP warnings and unknown cages remain unresolved.
Board wall time is unverified; use monotonic observations.

Still open: approved timing/management-MAC assignments, physical Hermes mapping
and readback, actual FPGA placement readback, full-stream hardware qualification,
and the broader FPGA-health/live-timestamp/decoder-counter work.

Bundle SHA-256:
`60a0e06f9cc00ef041952b7b7f67c142cd22400ab613b0ec4ee9a86c3a15f474`.
Application SHA-256:
`7ffbc5ed93b27088d1304a967ae284687e77a09c96af176a6218359833873554`.
Private artifact SHA-256:
`d2a801455554fe2e1346f33f7f814bb7a8b929a7e4e28c5b41aeff857dbd254a`.
Raw waveform-capture SHA-256:
`e0ffb0813ce1b20984a33224da5ae8219473fd3e4d814d2401c34553aa685080`.
Previous application: `/usr/bin/daphneServer.pre-identity-0150b66`.
