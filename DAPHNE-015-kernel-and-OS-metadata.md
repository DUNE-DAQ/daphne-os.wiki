# DAPHNE-015: kernel and OS metadata

Introduced in **75972de**, retained and retested in deployed **4e74f10**;
firmware remains **3f17f1b / ABI 2.0**.
This adds version reporting, not a new OS image.

## What can we read?

| v0.5 row | Reported on DAPHNE-015 | What it does not prove |
| --- | --- | --- |
| I091: kernel release | `6.18.10-xilinx-g4f7afe14f724` | Kernel binary authenticity |
| I092: OS version | `petalinux`, `2026.1-release-s06060014`, display name | Server or firmware version |
| I093: rootfs identity, partial | Optional build/image labels are unavailable | Current rootfs integrity or installed-file identity |

Seven typed observations include quality, source and acquisition times.
Missing values stay unavailable; the server never substitutes its Git commit
for an OS build ID. Release metadata is parsed without executing shell text.
Boot slot, boot marked-good, reset cause and watchdog health remain separate gaps.

## Check it from ONL

```bash
cd "$HOME/daphne015-server-runtime-4e74f10"
sha256sum --check --strict SHA256SUMS
source_inspect_dir=$(mktemp -d)
tar -xzf daphne-server-source-4e74f10.tar.gz -C "$source_inspect_dir"
PYTHONDONTWRITEBYTECODE=1 python3.9 \
  "$source_inspect_dir/daphne-server/scripts/verify_host_software.py" \
  --endpoint tcp://NP04-DAPHNE-015.CERN.CH:40001 \
  --proto-dir "$PWD" \
  --server-source "$source_inspect_dir/daphne-server" \
  --expected-server-commit 4e74f1071d09e16a15db597204c22debead2592c
```

This uses the existing CERN connection: one bookkeeping and two ordinary status
reads, no configuration writes, private identity or time-source opt-ins. Use
an approved SSH forward from elsewhere; never expose the server publicly.
ONL's existing Python 3.9.16/protobuf 6.33.5/pyzmq 25.1.2 passed this exported
client. Default Python 3.6 is too old. No Vivado is needed.

## What passed, and what remains?

33 host and 33 actual ARM suites; 208 Python tests per binding; native and live
OS metadata; full zero-BIAS configuration, five-AFE alignment, all 40 spybuffer
channels and existing telemetry/register regression. Runtime loader, 140
packaging tests, actual staging and ONL client checks pass. CERN settings and
the final applied front-end configuration were preserved.

A successful report proves the metadata is being reported correctly—not boot
recovery, rootfs integrity, verified UTC or overall FPGA health. Those remain
unqualified. The broader v0.5 Server Platform audit is still open.

[Runtime, source exports and hashes](DAPHNE-015-qualified-server-runtime) ·
[Server/client build instructions](Building-daphne-server-and-clients) ·
[Clock limitations](DAPHNE-015-host-clock-and-timesync).

Detailed evidence: `docs/host-software-verification.md` in the OS source export.
Its historical handoff-pending notes precede this page; the bundle README is current.
