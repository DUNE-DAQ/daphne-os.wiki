# FPGA health: what is actually checked

Deployed server and matching client **`4e74f10`**; unchanged self-trigger
firmware **`0x03F17F1B`**. No new OS/firmware flash or Vivado installation needed.

`ReadSystemStatus` reports a 16-item checklist. The current bench gives:

| Result | Meaning |
| --- | --- |
| 12 pass | Configuration/startup, image identity, clock locks, released timing/AFE resets, FE configuration, PL temperature and management observations |
| External timing: not ready | Expected: the board uses the local clock |
| Three unknown | Live timestamp progress, Hermes data-path operation and external reset/reload epoch |

Overall **NOT_READY** means "not ready for externally timed acquisition," not
"the board is broken." Unknown values never become passing zeros. This is
monitoring, not an interlock, production run permit or automatic recovery.

The added `afe_reset_released` check uses fresh admitted FPGA readback. Asserted
reset fails; missing/stale/inconsistent evidence is UNKNOWN. It does not infer
physical pin state or reset history. SC still owns bias requests; neither power
nor bias enable becomes a health decision, and instantaneous SPI busy is not a fault.

Linux's manager `state=operating` is cached programming bookkeeping. The empty
manager `status` does not mean no errors. We instead read the separate platform
configuration STAT; DAPHNE-015 returns `0x16907ffc`.
[Kernel manager](https://github.com/Xilinx/linux-xlnx/blob/4f7afe14f724/drivers/fpga/fpga-mgr.c),
[ZynqMP driver](https://github.com/Xilinx/linux-xlnx/blob/4f7afe14f724/drivers/fpga/zynqmp-fpga.c),
[AMD STAT definition](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Status-Register-00111).

Identity samples bracket timing reads. Known bad programming or mismatched
gateware invalidates the prior FE evidence; missing programming evidence skips
fabric reads. ADC admission now also invalidates a detected profile mismatch.
These checks cannot detect every external reset or lock out concurrent reloads:
**stop the server before reprogramming**.

## Use the saved bundle

On ONL, use the current owner-only runtime handoff:

```bash
cd "$HOME/daphne015-server-runtime-4e74f10"
sha256sum --check --strict SHA256SUMS
source_inspect_dir=$(mktemp -d)
tar -xzf daphne-server-source-4e74f10.tar.gz -C "$source_inspect_dir"
```

The server is already installed. Read `README.md`; do not overwrite a running
executable. Private identity/population settings stay in place. The handoff
contains exact ARM64 runtime bytes, matching bindings, privacy-filtered sources
and qualification evidence. Older 15-check clients are not interchangeable.

Using ONL's existing Python 3.9 environment:

```bash
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_fpga_health.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 --proto-dir "$PWD" \
  --expected-build-id 0x03F17F1B --expected-abi 0x20000 --mode self-trigger \
  --require-bench-profile
```

Exit zero means **reporting verified**, not "fully healthy." The client requests
private identity details for comparison but prints only redacted check results.
The detail flag is not authentication; use the approved control connection.

## Verification and next work

Passed: **33 host + 33 on-board C++ suites, 208 Python tests per binding**; health RPCs;
153 aggregate exchanges with both AFE orders/all 40 waveforms; 93 ADC exchanges
(80 conversions); SFP, private-identity and telemetry regressions. Final FE
evidence is valid, BIAS/BIASCTRL remain zero, approved MAC/IP files and live
management identity match, and ADC/SFP selectors are restored. Existing SFP
warnings remain visible. No live fault injection or full-stream board
qualification is claimed.

ABI 2.1 coherent timestamp and ABI 2.2 parser-history exports are source-tested,
but actual synthesis/routing and new-firmware/full-stream hardware qualification
remain pending. Installed ABI 2.0 cannot supply those observations. Acquisition
timestamp crossing, Hermes delivery and reset-epoch evidence remain separate gaps.
The last recorded Cooper probe timed out; no qualified synthesis result is claimed.

[Current runtime and provenance](DAPHNE-015-qualified-server-runtime) ·
[AFE readback and SC ownership](DAPHNE-015-AFE-global-and-SC-ownership) ·
[Server/client builds](Building-daphne-server-and-clients).
