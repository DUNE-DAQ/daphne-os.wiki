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

Server **78504f1** adds read-only `SystemStatusSnapshot.afe_global`:

- Raw POWERSTATE, reset and three grouped SPI busy flags: `0x80000000`.
- Bias-enable bit: `0x9400000C`, bit 0.
- Raw words, quality, monotonic acquisition times and firmware identity checks.

Absent/failed observations remain unavailable, not false. These are sequential
register samples, not a common latch, physical power measurement, busy history
or a new health verdict. Ordinary Configure/write policy is unchanged.

## Check it on ONL

```bash
cd "$HOME/daphne015-server-runtime-78504f1"
sha256sum --check --strict SHA256SUMS
source_inspect_dir=$(mktemp -d)
tar -xzf daphne-server-source-78504f1.tar.gz -C "$source_inspect_dir"
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_afe_global.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 --proto-dir "$PWD" \
  --server-source "$source_inspect_dir/daphne-server" \
  --expected-server-commit 78504f11dec0ebc5971bd0bbc9ba8b3f76ca89cd \
  --expected-build-id 0x3f17f1b --expected-abi 0x20000 --mode self-trigger
```

Three read-only RPCs; no private opt-ins or writes. Existing ONL Python 3.9 is
required, not default 3.6. No packages or Vivado need installing.

## Evidence and limits

33 host and 33 actual ARM suites, 203 Python tests per binding, native probes
and deployed AFE/full zero-BIAS regressions pass. Global/bias words were
**0x2 / 0x1**: reset clear, all busy flags clear. All five AFEs aligned and all
40 spybuffer channels were captured after full Configure. CERN configuration
and the final FE hash were preserved.

Physical transitions, full-stream and newer routed firmware remain unqualified.
Health is still **11 PASS / 1 external-timing FAIL / 3 UNKNOWN**; reading a bit
successfully does not make the board healthy. Do not toggle SC-owned equipment
state just to obtain a passing diagnostic.

## Reset-health follow-up — not deployed

Candidate **4e74f10** adds `afe_reset_released` to the health checklist: a fresh,
qualified asserted-reset sample fails; missing/stale/inconsistent evidence is
UNKNOWN. Bias/power decisions remain SC-owned; instantaneous SPI busy is not
treated as a fault. No automatic hardware action was added.

33 clean host and 33 actual ARM suites, 208 Python tests per binding and two
independently checked native probes pass. The probes observed reset released;
no physical reset was stimulated. Service/boot/protected settings and the valid
FE configuration remained unchanged. Candidate deployment/full RPC regression
and packaging are still pending. The installed server and ONL bundle above
remain **78504f1** with 15 checks; do not mix its client with the new 16-check verifier.

[Runtime, sources and verification](DAPHNE-015-qualified-server-runtime) ·
[Build the server and clients](Building-daphne-server-and-clients).
