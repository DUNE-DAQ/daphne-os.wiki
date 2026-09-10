# BiasEnable: SC request versus server readback

**SC decides whether to request bias energization.** The server executes local
operations and reports the FPGA state. The v0.5 workbook separates these:

| Variable | Owner / purpose |
| --- | --- |
| SC003 `SC.BiasEnableRequested` | SC-owned request; proposed SC interface, not a newly implemented wire command |
| I288 `AFE Global.BiasEnable` | Server-produced enable-register readback, consumed by SC |
| `BIASCTRL` | Separate 0–4095 DAC setpoint; legacy read returns its software cache |

An enable bit is **not measured voltage**. On this bench it was already 1 while
BIAS and BIASCTRL were zero. This work did not toggle it or introduce automatic
energization, shutdown, interlock or SC policy.

## What the server now reports

**Pending correction, not deployed:** installed `4e74f10` still calls
`setBiasEnable(true)` during aggregate Configure. Commit `bd47682` removes that
side effect; candidate `fb82e0a` adds client checks. DAQ keeps the numerical
BIASCTRL target but leaves enable alone. SC's dedicated request/authorization
contract remains pending; the existing explicit write command is unchanged.

The candidate passes 33 host/33 actual ARM suites and 216 Python tests per
binding. Both unchanged enable states and rejection of changed/stale/missing
samples are tested synthetically. No bias command or service restart was sent.
Live preservation, runtime packaging and the ONL update are still pending.
The command fingerprint becomes v2 (`bias_enable_command=none`), so the next
successful Configure will have a different hash. Avoid a firmware reload when
preserving SC state: the FPGA reset clears enable, and Configure must not restore
it automatically.

Server **4e74f10** retains the read-only `SystemStatusSnapshot.afe_global`
introduced in 78504f1:

- Raw POWERSTATE, reset and three grouped SPI busy flags: `0x80000000`.
- Bias-enable bit: `0x9400000C`, bit 0.
- Raw words, quality, monotonic acquisition times and firmware identity checks.

Absent/failed observations remain unavailable, not false. These are sequential
register samples, not a common latch, physical power measurement, busy history
or a new health verdict. Ordinary Configure/write policy is unchanged.

## Check it on ONL

```bash
cd "$HOME/daphne015-server-runtime-4e74f10"
sha256sum --check --strict SHA256SUMS
source_inspect_dir=$(mktemp -d)
tar -xzf daphne-server-source-4e74f10.tar.gz -C "$source_inspect_dir"
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_afe_global.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 --proto-dir "$PWD" \
  --server-source "$source_inspect_dir/daphne-server" \
  --expected-server-commit 4e74f1071d09e16a15db597204c22debead2592c \
  --expected-build-id 0x3f17f1b --expected-abi 0x20000 --mode self-trigger
```

Three read-only RPCs; no private opt-ins or writes. Existing ONL Python 3.9 is
required, not default 3.6. No packages or Vivado need installing.

## Evidence and limits

33 host and 33 actual ARM suites, 208 Python tests per binding, native probes
and deployed AFE/full zero-BIAS regressions pass. Global/bias words were
**0x2 / 0x1**: reset clear, all busy flags clear. All five AFEs aligned and all
40 spybuffer channels were captured after full Configure. CERN configuration
and the final FE hash were preserved.

Physical transitions, full-stream and newer routed firmware remain unqualified.
Health is **12 PASS / 1 external-timing FAIL / 3 UNKNOWN**; reading a bit
successfully does not make the board healthy. Do not toggle SC-owned equipment
state just to obtain a passing diagnostic.

## Reset-health follow-up — deployed and tested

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

[Runtime, sources and verification](DAPHNE-015-qualified-server-runtime) ·
[Build the server and clients](Building-daphne-server-and-clients).
