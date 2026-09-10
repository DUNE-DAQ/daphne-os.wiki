# BiasEnable: SC request versus server readback

**SC decides whether to request bias energization.** The server executes local
operations and reports the FPGA state. The v0.5 workbook separates these:

| Variable | Owner / purpose |
| --- | --- |
| SC003 `SC.BiasEnableRequested` | SC-owned request; proposed SC interface, not a newly implemented wire command |
| I288 `AFE Global.BiasEnable` | Server-produced enable-register readback, consumed by SC |
| `BIASCTRL` | Separate 0–4095 DAC setpoint; legacy read returns its software cache |

An enable bit is **not measured voltage**. On this bench it was already 1 while
BIAS and BIASCTRL were zero. No enable toggle, automatic energization, shutdown
or new interlock was introduced.

## What the server now reports

The correction below was qualified and bundled as fb82e0a. It is retained in
[currently deployed 79f6e5d](Mezzanine-status-candidate), with preservation tests
repeated successfully. Its matching ONL handoff is pending.

**Deployed and verified:** server `fb82e0a` removes the unconditional
`setBiasEnable(true)` from aggregate Configure and adds client checks.
DAQ keeps the numerical
BIASCTRL target but leaves enable alone. SC's dedicated request/authorization
contract remains pending; the existing explicit write command is unchanged.

33 host/33 actual ARM suites and 216 Python tests per binding pass. Enable1 was
preserved through server-only deployment, both Configure orders and all 40
spybuffer channels; unchanged0 and failure cases remain synthetic-only.
Firmware, runtime, Hermes, boot and CERN settings were unchanged. BIAS/BIASCTRL
stayed zero; normal AFE reset pulses remain. Health is still 12 PASS/1 external
timing FAIL/3 UNKNOWN. Exact runtime/native loader, image pin 1039f46, all 140
packaging tests and the 41-file ONL handoff are verified.
The command fingerprint is now v2 (`bias_enable_command=none`), so its hash
changed as expected. Avoid a firmware reload when
preserving SC state: the FPGA reset clears enable, and Configure must not restore
it automatically.

Server **fb82e0a** retains the read-only `SystemStatusSnapshot.afe_global`
introduced in 78504f1:

- Raw POWERSTATE, reset and three grouped SPI busy flags: `0x80000000`.
- Bias-enable bit: `0x9400000C`, bit 0.
- Raw words, quality, monotonic acquisition times and firmware identity checks.

Absent/failed observations remain unavailable, not false. These are sequential
register samples, not a common latch, physical power measurement, busy history
or a new health verdict. Only the unwanted implicit Configure enable write was
removed; the explicit low-level enable command remains available.

## Check it on ONL

The pinned command below reproduces the **fb82e0a** qualification. It correctly
rejects the now-installed 79f6e5d build. Use matching new source/bindings once
the new ONL handoff is published; do not bypass the revision check.

Use the matching fb82e0a source/bindings. Five exported clients passed from ONL:
18 read-only exchanges with before/after bookkeeping guards. The previous
4e74f10 bundle is unchanged and does not contain the ownership correction.

```bash
cd "$HOME/daphne015-server-runtime-fb82e0a"
sha256sum --check --strict SHA256SUMS
source_inspect_dir=$(mktemp -d)
tar -xzf daphne-server-source-fb82e0a.tar.gz -C "$source_inspect_dir"
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_afe_global.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 --proto-dir "$PWD" \
  --server-source "$source_inspect_dir/daphne-server" \
  --expected-server-commit fb82e0a6f6607e9486a98ed6fc1a26b07b0b0665 \
  --expected-build-id 0x3f17f1b --expected-abi 0x20000 --mode self-trigger
```

Three read-only RPCs; no private opt-ins or writes. Existing ONL Python 3.9 is
required, not default 3.6. No packages or Vivado need installing.

## Previous readback qualification and limits

33 host and 33 actual ARM suites, 208 Python tests per binding, native probes
and deployed AFE/full zero-BIAS regressions pass. Global/bias words were
**0x2 / 0x1**: reset clear, all busy flags clear. All five AFEs aligned and all
40 spybuffer channels were captured after full Configure. CERN configuration
and the final FE hash were preserved.

Physical transitions, full-stream and newer routed firmware remain unqualified.
Health is **12 PASS / 1 external-timing FAIL / 3 UNKNOWN**; reading a bit
successfully does not make the board healthy. Do not toggle SC-owned equipment
state just to obtain a passing diagnostic.

## Previous reset-health follow-up — 4e74f10

Server **4e74f10** adds `afe_reset_released` to the health checklist: a fresh,
qualified asserted-reset sample fails; missing/stale/inconsistent evidence is
UNKNOWN. Bias/power decisions remain SC-owned; instantaneous SPI busy is not
treated as a fault. No automatic hardware action was added.

Native probes and the full live RPC regression confirm reset released. Normal
Configure issued its existing AFE reset pulse; no held-reset fault was injected
and no physical pin was measured. The maintenance restart reloaded the same FPGA.
Full Configure restored the original FE hash; boot and protected settings were
preserved. Runtime/native loader, image pin and 140 packaging/audit tests pass.
Use the matching 16-check client; the old 78504f1 health client expects 15.

Using the source extracted above:

```bash
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_fpga_health.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 --proto-dir "$PWD" \
  --expected-build-id 0x3f17f1b --expected-abi 0x20000 \
  --mode self-trigger --require-bench-profile
```

Four read-only RPCs. This client requests private identity details for comparison
but exports only public results. It does not configure or reset equipment.

## Server-only maintenance

The guarded administrator deployment used `--job-mode=ignore-requirements`
for the server stop/start, after testing the dependency behavior with temporary
dummy services on systemd 255.21. Ordinary restart would propagate to the
runtime and reload firmware. All real dependencies were checked active and
unchanged; normal stop hooks and firmware admission remained enabled. This is
not an application restart API. See the
[systemd job-mode documentation](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemctl.xml).

Eight deployment snapshots and the live regressions confirmed enable1; they do
not measure short electrical glitches. Bookkeeping recorded 32 observations
during Configure (288.4 ms maximum). The exact server is now packaged and
verified on ONL; packaging/client checks made no board configuration writes.

[Runtime, sources and verification](DAPHNE-015-qualified-server-runtime) ·
[Build the server and clients](Building-daphne-server-and-clients).
