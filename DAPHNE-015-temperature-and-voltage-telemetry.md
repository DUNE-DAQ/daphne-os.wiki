# DAPHNE-015: temperature and voltage telemetry

Follow-up: [the schematic-backed carrier/services update](DAPHNE-015-carrier-telemetry-and-services)
resolves the ADC bus binding and GeneralInfo carrier temperature. This page
retains the older deployment's results and limitations.

Server `2dd11b9` deployed; self-trigger firmware `0x03F17F1B` unchanged.
Application update only: no OS reflash or Vivado needed.

## What changed?

| Patch | Plain explanation |
| --- | --- |
| `c4966e0` | ADC `readData(1)` means one scan of every enabled channel. Asking for 7/3 scans produced 49/9 values, but the voltage cache requires 7/3 |
| `2dd11b9` | Read the three Linux AMS die temperatures and export their names, Celsius values, quality, source and host observation times |
| `9caab83` | Client checks sensor identities, valid/missing data and advancing observation times |

The three names are `Temp_LPD`, `Temp_FPD`, `Temp_PL`; final readings were
40.536, 40.753 and 39.479 °C. Device/channel numbers are discovered, not fixed.
These are **SoC die temperatures, not board ambient**. The unnamed
`GeneralInfo.temperature` stays unavailable. Host observation time is not ADC
conversion time or verified UTC; no thermal alarms/interlocks were added.

## What passed?

Seven C++ suites on both workstation and board; five new Python tests plus
18 existing verifier tests. Live temperature quality/freshness checks pass.
After deployment, both zero-BIAS configurations pass: all five AFEs align,
all 40 channels give usable, unclipped captures. BIAS/BIASCTRL remain zero,
offset=2200/x1. MAC/IP and protected configuration checksums are unchanged.

## What is still blocked?

Real voltage acquisition. The scan-count bug is fixed, but ADS7138 setup still
fails on the configured bus. Live nodes are I2C 0/1 and SPI 2.0; old drivers
also expect I2C 2 and SPI 3.0. Missing drivers do not prove missing hardware.
Next establish controller/mux wiring before changing bindings. **No bus scans,
bus redirection or clock changes were made.** Voltage quality stays unavailable.

## Reuse it

Bundle in ONL home: `daphne015-telemetry-2dd11b9.tgz`, plus its `.sha256` file.
It includes source, ARM server/tests, Python protocol/clients, commands and raw
evidence. No credentials or MAC/IP values are included in these instructions.

```bash
sha256sum -c daphne015-telemetry-2dd11b9.tgz.sha256
tar -xzf daphne015-telemetry-2dd11b9.tgz
cd daphne015-telemetry-2dd11b9
sha256sum -c SHA256SUMS
```

Use the [build/client guide](Building-daphne-server-and-clients) to prepare
Python and the approved localhost SSH forward. Read-only verification:

```bash
python verify_server_v05.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --require-ams-temperatures
```

Exit 0 means these checks passed, not that voltage telemetry or all workbook
rows are qualified. Bundle `README.md` records guarded installation commands:
stop service **and** runtime target, replace the checked binary, start the
runtime target, then restore full FE configuration before alignment.

Detailed audit: bundle `telemetry-ams-verification.md`. Application commits
remain on the local development branch; this wiki page is published separately.
