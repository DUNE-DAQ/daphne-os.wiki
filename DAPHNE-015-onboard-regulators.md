# Onboard regulators: what changed and how to read them

Installed server **`a729c2b`**. Same firmware **`0x03F17F1B`**; no OS flash or
Vivado update. CERN MAC/IP and private identity unchanged; BIAS/BIASCTRL remain zero.

Four onboard regulators now report voltage, source current and module temperature:

| Reference | Rail | PMBus address |
| --- | --- | --- |
| U39 | +3.3VD | `0x12` |
| U42 | +2.1V analog intermediate | `0x16` |
| U33 | +3.6V analog intermediate | `0x32` |
| U36 | +1.8VD | `0x36` |

These are **not SiPM-channel currents or board-ambient temperatures**. The
regulators exist even without mezzanines. Host temperature alarms retain the
provisional **85/95/105 C** thresholds; no power-control action was added.

The old code used the wrong Linux bus number and signed voltage decoding.
We fixed both, required PEC error checking, and added before/after identity
checks plus raw evidence. No regulator configuration/calibration/fault-clear
writes. Implementation commits: `df3162b`, `eeb670b`, `a729c2b`.

U42/U33 retain pre-existing communication-fault flags. Manufacturer-specific
status reads failed; input-voltage support is unqualified. Missing values stay
missing, not zero. Successful readout does **not** mean "all rails healthy".

## Use the saved bundle

On ONL, login home: **`daphne015-regulators-a729c2b.tgz`**, mode 0600.
SHA-256: `3b22ca2c10500d08b07f456b863cb23f365aac32948a9d051461083e4797036d`.

```bash
cd "$HOME"
sha256sum daphne015-regulators-a729c2b.tgz
regulator_work=$(mktemp -d ./daphne-regulators.XXXXXXXX)
tar -xzf daphne015-regulators-a729c2b.tgz -C "$regulator_work"
cd "$regulator_work/regulator-bundle"
sha256sum -c SHA256SUMS
tar -xzf source-7f375ec.tar.gz
```

Use the Python environment from the [build guide](Building-daphne-server-and-clients)
and the approved SSH control forward:

```bash
python source/daphne-server/scripts/verify_regulator_monitor.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir proto \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --read-regulators --with-sfp
```

The seven exchanges check raw decoding, flags, freshness, rejected requests,
combined SFP reads and unchanged bookkeeping. Default status requests do not
read regulators. The new flag is `include_regulator_telemetry`; results are in
`SystemStatusSnapshot.regulators`.

Passed: **23 native + 23 ARM C++ suites, 93 Python tests**, all 40 waveforms,
80 CRC-checked ADC conversions, identity and existing FPGA-health checks.
Full-stream hardware and physical alarm trips remain unqualified.

The server is already installed. `operations/` preserves the guarded commands;
do not rerun deployment scripts blindly. Detailed limits and evidence are in
`source/docs/onboard-regulator-verification.md`.
