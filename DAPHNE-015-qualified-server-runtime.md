# DAPHNE-015: tested server runtime

The board, complete runtime archive and image pin now use server **702155b**
from `DUNE-DAQ/daphne-os`. It adds [host clock and time-service reporting](DAPHNE-015-host-clock-and-timesync).
Existing register/telemetry, compiled source/schema identity, independent
bookkeeping and management-link fixes are retained.
Typed parser-error history remains ready for future ABI 2.2 firmware.
This is a userspace bundle, **not a new firmware or OS image**.

## Where is the bundle?

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-702155b"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory; all 26 payload-file checksums were verified on ONL.
Contents: exact server/Hermes/private libraries, redacted test evidence,
matching Python bindings and privacy-filtered source exports. Start with `README.md`.
Runtime archive SHA-256:
`b2b05463c2944d4c94dd6e77accdd47c192cbbff575e8adbac80d57adb1099bd`.

`BUILD-METADATA.txt`, `LIVE-QUALIFICATION.json` and the archive's internal scope
record the native/live qualification. Handoff checksum-manifest digest:
`870e72b423283f5c74b4d66e3313031a328d6a41ce2afb6d89193f15fd206a78`.

## Source privacy and provenance

The server export starts at **702155b**; the OS integration export at **7c51383**
includes the reviewed image pin, systemd dependency and packaging guards.
Only the build-prerequisite README differs inside their server subtrees;
executable sources and schemas match. Known private MAC/IP
literals in legacy examples/scripts/docs become placeholders; one serialized
seed request is omitted. Production server/build sources are unchanged.
The manifests list every redaction/omission and before/after hashes.
These are modified exports, **not byte-identical Git snapshots** or a general
secret-audit guarantee. Private board configuration is not included.

Git-less source rebuilds report their revision unavailable; they do not acquire
the canonical binary's Git label. Both .proto source files remain unchanged.
Previous handoff directories, including **eecff61/bffea24/3f636f4**, are retained unchanged.
The old **13bc725** source snapshot
was not privacy-filtered; do not redistribute it as address-free.

## What changed in packaging?

- The source pin now names the tested OS-repository commit, not old daphneZMQ.
- Validation says `native-aarch64`: these tests ran on the actual ARM board,
  not QEMU. Staging checks that record and hashes; it does not rerun tests.
- The source supports ABI 2.0/2.1/2.2. Both overlay versions are checked;
  this does **not** qualify new firmware by itself.
- The server uses the existing OS `libsystemd.so.0` (native-tested at 255.21).
  It is not bundled or replaced; the image recipe declares the dependency.

## What passed?

31 host and 31 native ARM software suites, 185 Python tests with each binding,
native compiled-metadata and live management-link checks, full
self-trigger ABI 2.0 zero-bias configuration/bookkeeping, five-AFE alignment,
all 40 spybuffer channels, and six telemetry/register regression suites pass.
A native loader check proves use of packaged private libraries and existing OS
libsystemd; all 127 packaging
tests and actual runtime staging pass. MAC/IP, private identity and the original
FE configuration hash were preserved; no automatic server restarts occurred.
Source exports were compared file-by-file with their base Git revisions;
all unlisted files are byte-identical and modified Python/shell examples pass
syntax checks. Known board MAC/IPv4 literals are absent from the handoff.
The exported clock client also passes imports and its three-request read-only
RPC check from ONL using existing Python 3.9.16, protobuf 6.33.5 and pyzmq 25.1.2.
No Python packages were installed or upgraded.

The normal application maintenance restart reloaded the same **3f17f1b**
firmware, ABI 2.0. Its native timestamp and parser-history fields correctly
remain unavailable. No new firmware was flashed. Full zero-BIAS Configure
preceded final policy checks: generator enable 1, selectors 0/0, BIAS/BIASCTRL
zero. Metadata agreed on all 48 maintenance bookkeeping observations, including
32 during Configure, and through both live RPC paths. See
[clock and deployment details](DAPHNE-015-host-clock-and-timesync).

Time-service queries and default/opt-in/default peer privacy pass. The board
remains unsynchronized with zero processed NTP packets; offset/age are unavailable.
No NTP or clock-setting changes were made. Successful reporting is not verified UTC.

Still pending: routed ABI 2.1/2.2 firmware, full-stream hardware tests, calibrated
current measurements, Hermes delivery and a complete new image. External
timing remains unready on this local-clock bench. Approved time-source and missing
database/link assignments also remain open. No overall healthy-board claim.

No Vivado is needed for this userspace archive. Pending firmware synthesis
still requires the qualified tools and a reachable Cooper build host.

[Build the server and clients](Building-daphne-server-and-clients).
