# DAPHNE-015: v0.6 checkpoint

**Deployed server `a23e5a9`; pushed release `03feac9`** on
[fix/server-v05-register-coverage](https://github.com/DUNE-DAQ/daphne-os/tree/fix/server-v05-register-coverage).
Firmware remains self-trigger `3f17f1b` / ABI 2.0. CERN configuration,
runtime/Hermes and SC BiasEnable=1 were preserved; BIAS/BIASCTRL remain zero.

[Download v0.6](https://github.com/DUNE-DAQ/daphne-os/blob/fix/server-v05-register-coverage/docs/releases/v0.6/DAPHNE_Operations_Variable_Ownership_Draft_v0.6.xlsx)
and read the [release notes and missing work](https://github.com/DUNE-DAQ/daphne-os/blob/fix/server-v05-register-coverage/docs/releases/v0.6/README.md).

- 102 server implementation issues resolved; 149 still open.
- Resolved rows retain hardware/qualification caveats. Green is not an overall health claim.
- Original v0.5 and non-server assessments are preserved.
- Fan PWM/raw tach reporting is now live; physical RPM/stall/presence remains unqualified.

Tests: 35 host + 35 actual ARM suites, 246 Python tests per binding and 144
packaging tests. All-channel zero-bias/alignment, collector, fan and no-mezzanine
checks pass. Health remains 12 PASS / 1 external-timing FAIL / 3 UNKNOWN.

## ONL bundle

On np04-onl-004:

```bash
cd "$HOME/daphne015-server-v0.6-a23e5a9"
sha256sum --check --strict SHA256SUMS
```

13 files including the manifest, owner-only, hash-verified. Start with
`USE-THIS-BUNDLE.txt`. This is the deployed **userspace runtime and report**,
not a bootable OS/firmware image. Earlier bundles are unchanged.
Source and matching clients are in the pushed Git branch.

Do not rerun the completed deployment job. A normal `daphne.service` restart
can pull in FPGA/runtime dependencies and reset SC-owned state; use the
documented, guarded administrator workflow for future maintenance.

Remaining: calibrated current/analog and fitted mezzanine/Qt tests; missing
timing/MAC/Hermes assignments; three SFP paths; physical fan qualification;
bus counters/full command audit; SC authorization/protection contracts;
routed firmware/full-stream/image tests; and proven underground boot recovery.
No Cooper synthesis job has run. The release commit records these limits.
