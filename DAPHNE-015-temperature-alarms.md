# DAPHNE-015: temperature alarms

Server `4558bbf`, client checks `72dafbc`, qualification `19443c8`.
Same self-trigger ABI 2 firmware `0x03F17F1B`; no FPGA or network update.

Every named temperature now reports its active limits and alarm evaluation,
including the carrier reading in GeneralInfo. Default limits are **85 C warning,
95 C high, 105 C critical**, with a **5-second maximum observation age**.
These are provisional high commissioning limits, not certified safe ratings.
This feature reports only: it does not shut down the board, modify sensor
comparators or change the existing enable/protection policy.

States: Good, Warning, High, Critical, Missing, Invalid and Stale. An absent
evaluation means unknown/older server, not Good. Invalid or stale data is never
treated as cool. Evaluation is sampled and non-latching; external monitoring
must still detect stale replies or a missing server.

## Change the limits

Startup options, with equivalent environment-variable names:

```text
--temperature-warning-c       DAPHNE_TEMP_WARNING_C
--temperature-high-c          DAPHNE_TEMP_HIGH_C
--temperature-critical-c      DAPHNE_TEMP_CRITICAL_C
--temperature-maximum-age-ms   DAPHNE_TEMP_MAXIMUM_AGE_MS
```

CLI overrides environment. Thresholds must be finite and strictly ordered;
invalid policies exit 78 before hardware initialization. Plan any service
restart and restore the full zero-BIAS FE configuration before alignment.
Do not change CERN MAC/IP or network files to configure these limits.

## Verify

Use the [build guide](Building-daphne-server-and-clients), matching generated
protobufs and the approved SSH forward. This check is read-only:

```bash
python daphne-server/scripts/verify_server_v05.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --require-ams-temperatures --require-carrier-temperature \
  --require-voltages --require-services --require-temperature-alarms
```

Passed: 14 native and 14 on-board ARM C++ suites, five new Python tests,
live policy/readout checks, and the 153-exchange all-channel zero-BIAS regression.
The carrier read 31.4375 C and three die sensors 38.577..39.619 C: all Good.
Fault/high/stale cases were synthetic tests, not physical overheating tests.
No automatic server restart occurred; approved live MAC/IP/route and all eight
protected file checksums remained unchanged.

ONL-home application bundle: `daphne015-temperature-alarms-4558bbf.tgz`.
Includes server, 14 ARM tests, matching protobufs, committed source, clients,
qualification reports, raw waveforms and checksum manifests. Runtime libraries
are unchanged. Previous binary:
`/usr/bin/daphneServer.pre-temperature-alarm-4558bbf`.

Server SHA-256:
`f9178dfc9c799b6e25c166f2199c46095b593b4074c48c2ceec3a2ccef19e3d0`.

[Bookkeeping](DAPHNE-015-server-bookkeeping) remains enabled. ADS1261 current
readout, authoritative identity imports, SFP diagnostics and remaining FPGA-health
exports are separate unfinished work; this page does not claim full v0.5 coverage.
