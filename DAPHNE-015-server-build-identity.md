# DAPHNE-015: identify the server and its schema

**Native-tested candidate eecff61; not deployed.** The board still runs bffea24.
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

After qualified installation, with matching sources/bindings and an approved
SSH forward:

```bash
python daphne-server/scripts/verify_server_build.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/matching/protobuf \
  --server-source /path/to/pinned/daphne-server \
  --expected-server-commit eecff616ea6841732e9422c7af6afaa2b06c4ce9
```

Default: two software-only reads, exact source/schema checks and an advancing
heartbeat from the same process. Add `--include-system-status` to compare the
ordinary hardware-status reply too. The current bffea24 correctly fails this
new check because it does not yet supply these fields.

Passed: **28 host + 28 actual ARM software suites**, **162 Python tests with
each binding version**, Make/Ninja incremental-build fixtures, two native
metadata samples and candidate `--help`. Services, boot, installed executable/
library hashes and protected/private files stayed unchanged. No restart,
firmware reload or network/front-end change occurred.

Next: guarded deployment, live RPC and full zero-BIAS regression, then the
complete runtime/image-pin/ONL-home handoff. The existing
[qualified bffea24 bundle](DAPHNE-015-qualified-server-runtime) remains current.
Cooper is still unreachable; no new firmware synthesis job was started.

Detailed checkout report: `docs/software-build-verification.md`.
[Build the server and clients](Building-daphne-server-and-clients).
