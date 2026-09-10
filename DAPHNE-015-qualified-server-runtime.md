# DAPHNE-015: tested server runtime

The board, complete runtime archive and image pin now use server **3556811**
from `DUNE-DAQ/daphne-os`, including [host-resource telemetry](DAPHNE-015-host-resources).
This is a userspace bundle, **not a new firmware or OS image**.

## Where is the bundle?

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-3556811"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory; all 16 handoff file checksums were verified on ONL.
Contents: exact server/Hermes/private libraries, redacted test evidence,
prepared scripts and privacy-filtered source exports. Start with `README.md`.
Runtime archive SHA-256:
`38f9a18f716e32b2c3d48b37ee2c1b6d65953ee411a45e56e26387f6a56a0b56`.

## Source privacy and provenance

The server export starts at **3556811**; the OS integration export at **6dcd12a**
includes the image pin/docs and a standalone-probe fix. Known private MAC/IP
literals in legacy examples/scripts/docs become placeholders; one serialized
seed request is omitted. Production server/build sources are unchanged.
The manifests list every redaction/omission and before/after hashes.
These are modified exports, **not byte-identical Git snapshots** or a general
secret-audit guarantee. Private board configuration is not included.

The previous `daphne015-server-runtime-13bc725` directory is retained unchanged.
Its older source snapshot was not privacy-filtered; do not redistribute it as
address-free. It is separate from the previous runtime tarball.

## What changed in packaging?

- The source pin now names the tested OS-repository commit, not old daphneZMQ.
- Validation says `native-aarch64`: these tests ran on the actual ARM board,
  not QEMU. Staging checks that record and hashes; it does not rerun tests.
- The source supports ABI 2.0/2.1. Both overlay versions are checked;
  this does **not** qualify new firmware by itself.

## What passed?

25 ARM software suites, 109 Python tests, live self-trigger ABI 2.0 zero-bias
register regression, and a loader check proving use of the packaged libraries.
All 101 packaging tests pass. The board's services, identity and protected
settings remained unchanged during the final loader check.
Source exports were compared file-by-file with their base Git revisions;
all unlisted files are byte-identical and modified Python/shell examples pass
syntax checks. Known board MAC/IPv4 literals are absent from the handoff.

Still pending: routed ABI 2.1 firmware, full-stream hardware tests, calibrated
current measurements, Hermes delivery and a complete new image. External
timing remains unready on this local-clock bench. No overall healthy-board claim.

No Vivado is needed for this userspace archive. Pending firmware synthesis
still requires the qualified tools and a reachable Cooper build host.

[Build the server and clients](Building-daphne-server-and-clients).
