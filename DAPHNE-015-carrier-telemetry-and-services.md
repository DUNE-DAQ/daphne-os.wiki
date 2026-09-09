# DAPHNE-015: the schematic settled it

Server **56b390f is deployed**, using the same FPGA build **0x03F17F1B**.
No reflash or Vivado synthesis was needed. Application source remains on the
local `fix/server-v05-register-coverage` branch; a source snapshot is bundled.

## What changed

| Before | Correction |
| --- | --- |
| Old daphneZMQ ADC code opened `/dev/i2c-1` | The schematic puts both ADS7138s on **PS I2C1**, now `/dev/i2c-0`. Resolve controller `ff030000`, not a fixed Linux number |
| GeneralInfo temperature had no identified source | Read real carrier **U9 MCP9808 at 0x18**; keep the three separate AMS die temperatures |
| Board has no mezzanines, but server tried initializing them | Explicit operator policy `DAPHNE_NO_MEZZANINES=1`; no mux/downstream initialization |
| Services offered little protocol-visible context | Export eight unit observations: state/result, available PID/restarts/exit information, invocation ID and times; also kernel/OS and configured app name |

Reference: internal `DAPHNE_Mezz_V2_Schematic.pdf`, drawing 177020 rev 0,
2026-05-22, sheets 6 and 13. PDF SHA-256:
`d9750668c02f5af5024301bf820f3e248858cd4ffd93af05db637a2165b78794`.
The drawing is not republished. Narrow ID/status reads confirmed the devices;
no broad bus scan. Relevant legacy branches include `server` at `4be8e3a` and
`feature/BIAS_voltage_controller` at `9a5c3f9`: the ADC functionality was there.

Four temperature sources are now identified, so no existing temperature field
was deleted. Wire additions preserve old field numbers. Missing measurements
remain invalid/NaN, not invented zero. Service state is not hardware readiness;
invocation ID is not authentication or a heartbeat. No credentials, MAC/IP
values, command lines or environment dumps are returned by this collector.

## What passed

- Ten native and ten ARM test-suite runs; 29 Python checks.
- Final protocol check: 16 exchanges, ten voltage values with advancing
  acquisition time, four temperatures, eight service observations, rejection
  checks and fresh register-51 readback on all five AFEs.
- Full zero-BIAS setup in two AFE orders: **153 exchanges**, alignment and
  four usable spy-buffer waveforms on **all 40 channels** per pass.
- CERN MAC/IP and protected settings unchanged; server active, no restarts.

Example supply readings: **3.304, 1.809, 1.801, 3.298, −5.028 V** for
3V3PDS, 1V8PDS, 1V8A, 3V3A and Minus5VA. Carrier **29.875 °C**;
LPD/FPD/PL **37.210/38.779/38.437 °C**. These are not calibration results.
VBIAS0/1 still read **0.461/0.271 V** with zero commands; residuals are reported,
not clipped or claimed to be physical zero. BIASCTRL remains zero.

## Bundle and commands

ONL home contains **`daphne015-carrier-services-56b390f.tgz`** plus its checksum.
It contains server, ARM tests, matching Python bindings, source **74693e9**,
five small commits as a patch series, reports and raw captures. Existing runtime
libraries are reused. The README includes guarded, step-by-step installation
commands; the update is already installed, so do not reinstall it casually.

From ONL home, extract into a fresh directory:

```bash
sha256sum -c daphne015-carrier-services-56b390f.tgz.sha256
test ! -e daphne015-carrier-services-56b390f
tar -xzf daphne015-carrier-services-56b390f.tgz
cd daphne015-carrier-services-56b390f
sha256sum -c SHA256SUMS
python3 -m venv client-venv
client-venv/bin/python -m pip install pyzmq==26.4.0 protobuf==6.30.1
```

With the approved SSH forward listening on localhost:44015:

```bash
client-venv/bin/python verify_server_v05.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --require-ams-temperatures --require-carrier-temperature \
  --require-voltages --require-services
```

This check does not configure the board. After a maintenance restart, use the
README's explicit full zero-BIAS procedure **before alignment**. It applies
offset=2200/x1, trim=0, VGAIN=1700 and BIAS/BIASCTRL=0; generator-enable policy
is unchanged. See [building server and clients](Building-daphne-server-and-clients).

## Still open

The **onboard** ADS1261 current monitor and regulators still have unresolved
legacy driver bindings; they are not absent merely because no mezzanines are
fitted. Firmware live timestamp/error/identity exports, external timing,
full-stream/DAQ, nonzero-bias calibration and Ethernet-only boot recovery remain
separate work. No Cooper synthesis was launched for this software-only ADC fix.
The board wall clock is unverified; reported times are not certified UTC.
