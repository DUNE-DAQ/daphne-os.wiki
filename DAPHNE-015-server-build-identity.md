# DAPHNE-015: identify the server and its schema

Current server **702155b** retains this feature; see the
[current runtime and handoff](DAPHNE-015-qualified-server-runtime).
The eecff61 record below describes its original qualification.
Firmware remains 3f17f1b, ABI 2.0.
Small commits: `4a20887` (server/build metadata), `eecff61` (client checks).

The new status fields identify the server's Git revision, clean/dirty state,
committed source tree, exact high/low protobuf source hashes, envelope version,
compiler, architecture and build-time Protobuf version. No private values,
build-machine paths, credentials or Git remotes are included.

The metadata is compiled in and available through both normal status and the
independent bookkeeping request, including while Configure is busy. Git-less
exports report the source revision unavailable. A dirty tree is labelled dirty.
Schema hashes identify exact source text; they are not proof of compatibility,
authentication, firmware health or the versions of other services.

With matching sources/bindings and an approved
SSH forward:

```bash
python3.9 daphne-server/scripts/verify_server_build.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/matching/protobuf \
  --server-source /path/to/pinned/daphne-server \
  --expected-server-commit 702155b8068823118fd7dbecd2f4a982ec031785
```

Default: two software-only reads, exact source/schema checks and an advancing
heartbeat from the same process. Add `--include-system-status` to compare the
ordinary hardware-status reply too. Historical bffea24 correctly fails this
new check because it does not yet supply these fields.

Original eecff61 qualification: **28 host + 28 actual ARM software suites**, **162 Python tests with
each binding version**, Make/Ninja incremental-build fixtures, two native
metadata samples and candidate `--help`. That standalone phase changed no runtime.

Deployment then replaced only the stopped server executable and restarted the
normal stack with the same firmware. Live metadata agrees through both RPC paths
and on all 48 maintenance bookkeeping replies, including 32 during Configure.
Both 153-exchange aggregate runs, five-AFE alignment, all 40 spybuffer channels
and six telemetry suites pass. Final BIAS/BIASCTRL are zero, generator enable 1,
current selectors 0/0; protected CERN settings and dependency hashes match.
Zero automatic restarts. Health remains **11 PASS / 1 timing FAIL / 3 UNKNOWN**.

An initial staging permission error and supplemental Python-wrapper error were
corrected before their respective maintenance steps; neither required a server
patch or weaker guard. Their evidence is retained in the detailed report.

The original complete eecff61 runtime bundle remains
in `$HOME/daphne015-server-runtime-eecff61` on ONL. Its native packaged-library
loader/CLI smoke, actual staging, **126 packaging tests** and all 22 handoff
payload checksums pass. Image pin updated; older bundles retained.
Newer firmware, full-stream/image, other service versions and the remaining
hardware/database evidence are still open.
Cooper is still unreachable; no new firmware synthesis job was started.

Detailed checkout report: `docs/software-build-verification.md`.
[Build the server and clients](Building-daphne-server-and-clients).
