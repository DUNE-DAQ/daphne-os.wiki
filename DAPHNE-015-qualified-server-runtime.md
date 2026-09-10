# DAPHNE-015: tested server runtime

The board, complete runtime archive and image pin now use server **eecff61**
from `DUNE-DAQ/daphne-os`. Existing register/telemetry fixes are retained;
compiled server/schema identity now agrees through system status and independent
bookkeeping, including during Configure. Management-link telemetry is retained.
Typed parser-error history remains ready for future ABI 2.2 firmware.
This is a userspace bundle, **not a new firmware or OS image**.

## Where is the bundle?

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-eecff61"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory; all 22 payload-file checksums were verified on ONL.
Contents: exact server/Hermes/private libraries, redacted test evidence,
matching Python bindings and privacy-filtered source exports. Start with `README.md`.
Runtime archive SHA-256:
`a0d8f6cc6fdda60b46e2dedf7bc95eb1d565a9a8e82b7a5d343f24a65f48bbea`.

`BUILD-METADATA.txt`, `LIVE-QUALIFICATION.json` and the archive's internal scope
record the native/live qualification. Handoff checksum-manifest digest:
`e41bc5087db7d4fb4688fbb89dd95d1d1d7b449f8766e5540d2b9a2dc0d41def`.

## Source privacy and provenance

The server export starts at **eecff61**; the OS integration export at **3052e65**
includes the reviewed image pin and packaging guards. Known private MAC/IP
literals in legacy examples/scripts/docs become placeholders; one serialized
seed request is omitted. Production server/build sources are unchanged.
The manifests list every redaction/omission and before/after hashes.
These are modified exports, **not byte-identical Git snapshots** or a general
secret-audit guarantee. Private board configuration is not included.

Git-less source rebuilds report their revision unavailable; they do not acquire
the canonical binary's Git label. Both .proto source files remain unchanged.
Previous handoff directories, including **bffea24/3f636f4**, are retained unchanged.
The old **13bc725** source snapshot
was not privacy-filtered; do not redistribute it as address-free.

## What changed in packaging?

- The source pin now names the tested OS-repository commit, not old daphneZMQ.
- Validation says `native-aarch64`: these tests ran on the actual ARM board,
  not QEMU. Staging checks that record and hashes; it does not rerun tests.
- The source supports ABI 2.0/2.1/2.2. Both overlay versions are checked;
  this does **not** qualify new firmware by itself.

## What passed?

28 host and 28 native ARM software suites, 162 Python tests with each binding,
native compiled-metadata and live management-link checks, full
self-trigger ABI 2.0 zero-bias configuration/bookkeeping, five-AFE alignment,
all 40 spybuffer channels, and six telemetry/register regression suites pass.
A native loader check proves use of packaged libraries; all 126 packaging
tests and actual runtime staging pass. MAC/IP, private identity and the original
FE configuration hash were preserved; no automatic server restarts occurred.
Source exports were compared file-by-file with their base Git revisions;
all unlisted files are byte-identical and modified Python/shell examples pass
syntax checks. Known board MAC/IPv4 literals are absent from the handoff.

The normal application maintenance restart reloaded the same **3f17f1b**
firmware, ABI 2.0. Its native timestamp and parser-history fields correctly
remain unavailable. No new firmware was flashed. Full zero-BIAS Configure
preceded final policy checks: generator enable 1, selectors 0/0, BIAS/BIASCTRL
zero. Metadata agreed on all 48 maintenance bookkeeping observations, including
32 during Configure, and through both live RPC paths. See
[deployment details](DAPHNE-015-server-build-identity).

Still pending: routed ABI 2.1/2.2 firmware, full-stream hardware tests, calibrated
current measurements, Hermes delivery and a complete new image. External
timing remains unready on this local-clock bench. No overall healthy-board claim.

No Vivado is needed for this userspace archive. Pending firmware synthesis
still requires the qualified tools and a reachable Cooper build host.

[Build the server and clients](Building-daphne-server-and-clients).
