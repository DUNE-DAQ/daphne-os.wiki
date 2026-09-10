# Mezzanine calibration: actual versus requested

This is the historical native qualification of **de420e0**, not deployed
standalone. The correction is now included in
[deployed 79f6e5d](Mezzanine-status-candidate), with live no-mezzanine checks
passing. Its exact runtime/image pin/ONL handoff are verified. No mezzanines are fitted.

## The bug

The configuration-read RPC returned calculated software calibration codes as
though they came from INA232 hardware. It now reads register 0x05 on both devices.
Requested codes remain available in separate fields. Legacy `3V3` means **CE**.

## Reading the response

- `shunt_cal_5V/3V3`: actual codes, usable only with GOOD quality.
- `requested_shunt_cal_*`: requested codes, not measurements.
- `calibration_matches_requested`: comparison, not automatic correction.
- `block_enabled/driver_configured`: software bookkeeping, not physical presence
  or a fresh proof that protection settings are valid.
- Monotonic acquisition times are not UTC or simultaneous conversion timestamps.

Disabled or missing drivers give unavailable, not a successful zero value.
Actual zero is valid when acquired successfully. Old-server responses lack this
provenance and the new client labels them `legacy-unqualified`.

## What is safe to read?

The new path only selects the mux and reads manufacturer/calibration registers.
It never enables a block, writes calibration or changes power requests. Do not
add an alert-register read: reading Mask/Enable can clear its latch. See the
[TI INA232 register map](https://www.ti.com/lit/ds/symlink/ina232.pdf).
Existing protective monitoring is unchanged. Manufacturer ID checks are a
TI/address sanity check, not unique identification of the device model.

## What passed?

34 host and 34 actual Kria C++ suites; 222 Python tests per binding set. Tests
cover actual/requested mismatch, reset zero, missing/short/failed reads, changed
identity/calibration, reserved bits, timing and concurrent mux transactions.
Bus logs verify no downstream writes or alert reads. Full ARM build and native
candidate help pass; the installed service was not replaced or restarted.

Small commits: d212e13 (driver), de420e0 (protocol/client).
Native executable SHA-256:
`0adae2adff22b65eda2c46f7eb43c3a9643adc08a3ffae73d93f388b18708663`.

## Still to do

The subsequent [integrated status candidate 79f6e5d](Mezzanine-status-candidate)
now handles coherent quality/time, failures and alert history, with native tests
passed. It is deployed and live no-mezzanine/full regression passes; its runtime
handoff is verified. The native
proof above remains specific to **de420e0**. Physical readback and metrology need
populated hardware.

[Currently deployed runtime](DAPHNE-015-qualified-server-runtime) ·
[Build server and clients](Building-daphne-server-and-clients).
