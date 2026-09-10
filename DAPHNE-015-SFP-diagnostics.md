# DAPHNE-015: SFP inventory and diagnostics

Deployed server/client **`1dc613e`**; firmware **`0x03F17F1B`** unchanged.
This is an application update: no OS flash or Vivado/Lab required.

## What changed

Request **324**, `include_sfp_diagnostics=true`, returns six physical connector
records in response **325**. Normal status requests do not access the SFPs.
The PL I2C controller is identified by its hardware identity, not Linux bus
number. Reads temporarily select U32 mux `0x72`, then check restoration of its
previous safe route. No TX-disable, rate-select, power, GPIO or EEPROM-data
writes are made. This is opt-in measurement, not a passive operation.

| Workbook rows | Now available / limit |
| --- | --- |
| I227 | Verified presence; failed I2C reads mean **unknown**, not absent |
| I228–I231 | Module-advertised LOS/TX-fault/TX-disable and raw rate-select bits; not independent GPIO readback or proven rate-select wiring |
| I232–I239 | Vendor/OUI/part/revision/serial/date, nominal signaling rate and optical wavelength where applicable |
| I240–I244 | Temperature, voltage, TX bias, TX/RX optical power; raw evidence, calibration, thresholds and per-value quality |
| I245–I248 | Raw/decoded flags, DOM advertisement and separate identity/diagnostic EEPROM readability |
| I200–I202 | Acquired SFP temperatures use the existing observation-only 85/95/105-C alarm policy |

I238 is explicitly **MBd line signaling rate**, not payload Mbps or negotiated
Ethernet speed. Connector names are not yet approved Hermes LinkId mappings.
Unknown optional fields must not be interpreted as false/zero.

Checksums, internal/external calibration and advertised status follow
[SFF-8472](https://members.snia.org/document/dl/25916). Asserted flags are read
again after at least 100 ms and both observations retained. Unsupported modes
or invalid checksums withhold measurements. A host receipt timestamp does not
prove a fresh module ADC conversion; sequential reads are not atomic. Mux
restoration failure invalidates data and stops further routes. Kernel I2C
timeout behavior is not a server-enforced hard deadline.

## What the board actually showed

| Connector | Observation |
| --- | --- |
| GTH0 | Checked identity and five diagnostic values |
| TMG | Checked identity and four values; advertised TX disabled, so TX power withheld |
| GTR | Checked identity and five values; management connection remained reachable |
| GTH1/GTH2/GTH3 | No A0 response; presence and wiring status unknown |

TMG and GTR reported confirmed **RX high-warning flags (`0x0080`)**. We did
not change TX state or optical power. Passing readout tests does not certify
healthy links. The available schematic draws I2C to all six cages; installed
PCB revision/population and the suspected wiring defect still need physical
confirmation. Do not unplug the management link remotely.

## Reproduce

Use the approved localhost SSH forward and matching generated protobufs:

```bash
python source/daphne-server/scripts/verify_sfp_monitor.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir protobuf \
  --expected-build-id 0x03F17F1B \
  --require-inventory GTH0 TMG GTR --read-sfp
```

Run from the extracted bundle below, in a client environment with pyzmq 26.4.0
and protobuf 6.30.1. See [the build guide](Building-daphne-server-and-clients).
The five-exchange test acquires every route twice, independently decodes raw
evidence and verifies unchanged FE/process bookkeeping. Errors on non-required
cages remain errors, not qualified absence.

All **18 native and 18 ARM C++ suites**, **53 tracked Python tests**, the live
SFP check, **93-exchange ADC regression**, **153-exchange all-channel waveform
regression**, and **11-exchange telemetry/rejection check** passed. No automatic
server restarts occurred. Muxes returned to zero, the full FE configuration was
valid, BIAS/BIASCTRL remained zero, and the existing enable policy was preserved.
Protected files and approved live MAC/IP/gateway matched; none were changed.
Board wall time remains unverified; use monotonic timestamps for freshness.

External calibration/fault injection are unit-tested, not live-module tested.
Full-stream firmware, physical rate-select behavior, and protection-monitor
latency with fitted mezzanines remain unqualified. This board has no mezzanines.

## ONL home bundle

`daphne015-sfp-1dc613e.tgz` contains the ARM application/tests, matching Python
bindings, committed source/docs (`11f7eb1`), commands and private qualification
records. It is already deployed; do not blindly rerun deployment. Never copy
configuration-database analog/network settings as a side effect of monitoring.

Verify from the directory containing the extracted bundle:

```bash
sha256sum -c daphne015-sfp-1dc613e/SHA256SUMS
```

Bundle SHA-256:
`fe4010ef93d4af5b553d5a1441fbd5129837ace3aefd9932a38aa17d6bc289cb`.
Application SHA-256:
`007c4df1f495d4720ab4b1ae97111c29ba4911cae5e45b6e77b5c7961424af45`.
Raw waveform-capture SHA-256:
`7288f2682b33d4c0e004f5891a09bab5bf0843dea0df7d84efe25b4ef7e5e90a`.
Previous executable: `/usr/bin/daphneServer.pre-sfp-inventory-1dc613e`.
