# DAPHNE-015: tested server runtime

Current board/runtime: **a23e5a9**, image pin **b2fbd0d**. See the
[v0.6 checkpoint and current ONL bundle](DAPHNE-015-v0.6-register-checkpoint).
The **79f6e5d / cb8958c** handoff below is retained historical evidence.
[Mezzanine correction and live tests](Mezzanine-status-candidate).
This is a userspace bundle, **not an OS/firmware image. No Vivado needed.**

## Find and verify it

On np04-onl-004:

```bash
cd "$HOME/daphne015-server-runtime-79f6e5d"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory: **46 payload files plus the manifest**, all verified on ONL.
Start with README.md: exact deployed server, unchanged Hermes/libraries, matching
bindings, source exports and native/live qualification. OS libsystemd is unchanged.

Runtime SHA-256:
`efdb5159075852e31f2ef333e64f8a20071534bef876466713fdd0b027f39c1c`.
Manifest SHA-256:
`060fb8484a47870f6955e61e25d47a41f433b99bff16b18c95db4226dd1cf32e`.

## Run the read-only checks

Use existing Python 3.9, not default 3.6. No packages need installing.

```bash
onl_report_file=$(mktemp)
PYTHONDONTWRITEBYTECODE=1 python3.9 run-onl-checks.py > "$onl_report_file"
python3.9 -c 'import json,sys; r=json.load(open(sys.argv[1])); print("PASS" if r["success"] else "FAIL", r["exchanges"], "exchanges;", ", ".join(r["results"]))' "$onl_report_file"
```

**Six checks / 42 exchanges passed:** AFE/SC, OS, clock, build, FPGA-health
reporting and all five no-mezzanine status/calibration blocks. Actual CLI calls
correctly return unavailable/exit 2. Bookkeeping brackets confirm the same
process, boot and FE hash. No enable/configuration or firmware/network/time writes.

The helper extracts source and matching bindings privately beside the bundle.
It pins this qualified process/boot/configuration; after a restart or change it
fails deliberately and never repairs hardware. Details stay in the temporary
report, not in the sealed bundle.

## Build and staging

Server export base **79f6e5d**; OS integration **cb8958c**. Only the reviewed
server guide differs between those commits; production/build sources and schemas
are identical. User/uncommitted edits are excluded. Known MAC/IP examples use
placeholders; one serialized seed is omitted per export. See source-export-audit.json.
Modified exports are not exact Git snapshots or a general secret audit.

[Build instructions](Building-daphne-server-and-clients) and the bundle README
cover rebuilding/staging. **142 packaging tests** and actual staging pass; the
old fb82e0a archive is rejected without replacing staged files. Staging does not
build or flash an image.

## Safety and limits

Configure preserves SC-owned BiasEnable. BIAS/BIASCTRL remain zero; enable1,
offset2200/x1, trim0, VGAIN1700 and selectors0/0 are preserved. Normal AFE reset
pulses remain. Ordinary runtime/service restart can reload the FPGA and clear
enable; Configure deliberately does not re-enable it.

Native: **34 host + 34 Kria C++ suites; 240 Python tests per binding**.
Live: both AFE orders, alignment/all 40 channels, ADC and telemetry regressions.
Packaged-library Kria loader/help passes; Hermes was not executed for that check.
Health remains **12 PASS / 1 timing FAIL / 3 UNKNOWN**; the clock is unsynchronized.

No fitted-mezzanine/metrology, Qt event-loop, SC authorization, physical
enable/reset, full-stream/new-firmware or complete-image qualification is claimed.
Firmware and CERN settings are unchanged.

Previous **fb82e0a and 4e74f10** bundles remain byte-for-byte verified.
Older handoffs remain too; the 13bc725 export was not privacy-filtered—do not
redistribute it as address-free.
