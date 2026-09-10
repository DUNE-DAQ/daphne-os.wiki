# DAPHNE-015: tested server runtime

ONL bundle: **fb82e0a**, with
[SC-owned BiasEnable preserved by Configure](DAPHNE-015-AFE-global-and-SC-ownership).
The board now runs [79f6e5d, live-tested without mezzanines](Mezzanine-status-candidate);
its matching runtime handoff is pending. The bundle below is unchanged and lacks
the new mezzanine correction.
This is a **userspace bundle, not a new OS or firmware image**. No Vivado needed.

## Find and verify it

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-fb82e0a"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory; all **41 payload files** and their hashes were verified
on ONL. Start with `README.md`. It includes the exact server qualified for this bundle,
unchanged Hermes/private libraries, matching Python bindings, qualification
reports, source exports and read-only check helpers.

Runtime SHA-256:
`932106f611ee2b5fdd274cd6956678e804a99d4ebb9b7dd1d2b1e50cd5866644`.
Handoff manifest SHA-256:
`88dd42bd333778aa4ef546da10e9412ffeb130eef52e5a2731a0ba49865732b5`.

The previous **4e74f10** handoff is retained and all its hashes were rechecked.
It does **not** contain the SC-enable correction. Earlier handoffs also remain;
the old 13bc725 export was not privacy-filtered—do not redistribute it as address-free.

## What changed?

Configure no longer issues `setBiasEnable(true)`. SC owns the request;
the server reports the enable bit separately from the BIASCTRL DAC setpoint.
The explicit low-level enable command remains; dedicated SC authorization is
still pending. The configuration fingerprint is now v2, recording
`bias_enable_command=none`; a different hash is expected.

The qualified administrator-only update replaced the server without reloading
the FPGA. Ordinary restart would propagate to runtime/firmware. Do not use it
to preserve SC state: a fresh FPGA load clears enable, and Configure deliberately
does not restore it. Normal AFE reset pulses/alignment remain.

## What passed?

- **33 host / 33 actual ARM suites; 216 Python tests per binding set.**
- Both Configure orders, five-AFE alignment, all 40 spybuffer channels and
  inherited register/telemetry checks. Enable1 was preserved; unchanged0 and
  failure cases are synthetic-only, not physical transition tests.
- 48 bookkeeping observations, 32 during Configure; maximum 288.4 ms.
- Exact packaged-library ARM loader/help, actual staging and all **140 packaging
  tests**. The previous runtime is rejected by the new source pin without mutation.
- Five exported clients on ONL: **18 read-only exchanges**, including bookkeeping
  before/after confirming the same process, boot and valid FE hash. Existing
  Python 3.9.16/protobuf 6.33.5/pyzmq 25.1.2; no packages installed.

The runtime uses existing OS `libsystemd.so.0`, tested at 255.21; it is not
bundled or replaced. Firmware remains **3f17f1b / self-trigger ABI 2.0**.
Source support for ABI2.1/2.2 is not live qualification of newly routed firmware.
Native evidence predates deployment; the frozen live report records later
maintenance. Packaging and ONL checks caused no board configuration writes,
service restart or network/time changes.

## Sources and privacy

Server export base **fb82e0a**; OS integration base **1039f46**, including the
required-server pin. Their server subtrees are identical. Production/build files
and schemas match Git; uncommitted user changes are excluded.

Known board MAC/IP literals in examples/docs became placeholders, and one
serialized seed request was omitted per export. Every file was independently
compared with Git and all 13 modified Python/shell examples per export passed
syntax checks. See the redaction manifests and `source-export-audit.json`.
These are modified exports, not exact Git snapshots or a general secret audit.
Git-less rebuilds report revision unavailable, not the canonical binary's Git label.
Private board identity/network/service configuration is excluded.

## Limits

Final BIAS/BIASCTRL=0, offset2200/x1, trim0, VGAIN1700, enable1, selectors0/0.
Health remains **12 PASS / 1 external-timing FAIL / 3 UNKNOWN**. A passing report
does not mean a healthy board or verified bias voltage. The clock is unsynchronized.

Still open: SC authorization, physical enable/reset transitions, mezzanine
quality/calibration and other missing register producers, approved database/link
assignments, suspect SFP wiring/population, Hermes delivery, routed new firmware,
full-stream hardware and a complete OS image. The 251-row audit is not closed.

[Read-only checks and SC ownership](DAPHNE-015-AFE-global-and-SC-ownership) ·
[Build the server and clients](Building-daphne-server-and-clients).
