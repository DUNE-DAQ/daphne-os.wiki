# FPGA health: what is actually checked

Deployed server **`8a53161`**, client **`1431858`**; unchanged self-trigger
firmware **`0x03F17F1B`**. No new OS/firmware flash or Vivado installation needed.

`ReadSystemStatus` now reports a 15-item checklist. The current bench gives:

| Result | Meaning |
| --- | --- |
| 11 pass | Configuration/startup, image identity, clock locks, released timing resets, FE configuration, PL temperature and management observations |
| External timing: not ready | Expected: the board uses the local clock |
| Three unknown | Live timestamp progress, Hermes data-path operation and external reset/reload epoch |

Overall **NOT_READY** means "not ready for externally timed acquisition," not
"the board is broken." Unknown values never become passing zeros. This is
monitoring, not an interlock, production run permit or automatic recovery.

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

On ONL, in the login home: **`daphne015-fpga-health-8a53161.tgz`** (mode 0600).
Archive SHA-256:
`799e6fea2b9a92b647b1e3c6a97691ac8477f397c1738bd5d8b50dcb5be0a9b5`.

```bash
cd "$HOME"
sha256sum daphne015-fpga-health-8a53161.tgz
work=$(mktemp -d ./daphne-fpga-health.XXXXXXXX)
tar -xzf daphne015-fpga-health-8a53161.tgz -C "$work"
cd "$work/fpga-health-bundle"
sha256sum -c SHA256SUMS
tar -xzf source-376d116.tar.gz
```

The server is already installed. Read `README.md` and
`docs/server-fpga-health.md`; `operations/` preserves guarded deployment commands,
not a script to rerun blindly. Existing private identity/population files stay
in place. The archive contains ARM64 binaries, matching Python protobufs,
committed source and qualification evidence.

Using the Python environment from the [build guide](Building-daphne-server-and-clients)
and an approved SSH forward:

```bash
python daphne-server/scripts/verify_fpga_health.py \
  --endpoint tcp://127.0.0.1:44015 --proto-dir proto \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --require-bench-profile
```

Exit zero means **reporting verified**, not "fully healthy." The client requests
private identity details for comparison but prints only redacted check results.
The detail flag is not authentication; use the approved control connection.

## Verification and next work

Passed: **21 native + 21 on-board C++ suites, 87 Python tests**; health RPCs;
153 aggregate exchanges with both AFE orders/all 40 waveforms; 93 ADC exchanges
(80 conversions); SFP, private-identity and telemetry regressions. Final FE
evidence is valid, BIAS/BIASCTRL remain zero, approved MAC/IP files and live
management identity match, and ADC/SFP selectors are restored. Existing SFP
warnings remain visible. No live fault injection or full-stream board
qualification is claimed.

The firmware still needs a coherent cross-clock live timestamp export and
meaningful data-path/error/reset evidence. The existing timestamp transfer
already has a clock-domain warning in `endpoint.vhd`; merely exposing it is
insufficient. The OS TODO records the required tests. No synthesis was launched:
the configured Cooper SSH route currently times out.
