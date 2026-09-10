# DAPHNE-015: tested server runtime

**Current board: fb82e0a.** The [SC-enable correction is deployed and live-tested](DAPHNE-015-AFE-global-and-SC-ownership)
without a firmware reload. Its new bundle/image pin/ONL handoff are pending.
The **prior 4e74f10 bundle below does not include that correction**; its
version-pinned client commands may reject the newer board as intended.

The prior complete runtime archive and image pin use server **4e74f10**
from `DUNE-DAQ/daphne-os`. It adds [AFE reset health while preserving SC bias authority](DAPHNE-015-AFE-global-and-SC-ownership),
retains [kernel and OS metadata reporting](DAPHNE-015-kernel-and-OS-metadata)
and retains [host clock and time-service reporting](DAPHNE-015-host-clock-and-timesync).
Existing register/telemetry, compiled source/schema identity, independent
bookkeeping and management-link fixes are retained.
Typed parser-error history remains ready for future ABI 2.2 firmware.
This is a userspace bundle, **not a new firmware or OS image**.

## Where is the bundle?

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-4e74f10"
sha256sum --check --strict SHA256SUMS
```

Owner-only directory; all 35 payload-file checksums were verified on ONL.
Contents: exact server/Hermes/private libraries, redacted test evidence,
matching Python bindings and privacy-filtered source exports. Start with `README.md`.
Runtime archive SHA-256:
`bc1b0d60179d7d116f5cedc39b784772505e7cf9a00f0c410a6a6927478824e6`.

`BUILD-METADATA.txt`, `LIVE-QUALIFICATION.json` and the archive's internal scope
record the native/live qualification. The adjacent `SHA256SUMS` includes the
source-export audit and exported-client verification reports.
Handoff manifest SHA-256:
`0923e685a297f45208f7519418768d12e8c8bb8655509d8d5bc4c6ec765dbd9d`.

## Source privacy and provenance

The server export starts at **4e74f10**; the OS integration export at **4c5273e**
includes the reviewed image pin, systemd dependency and packaging guards.
Their entire server subtrees are identical. Known private MAC/IP
literals in legacy examples/scripts/docs become placeholders; one serialized
seed request is omitted. Production server/build sources are unchanged.
The manifests list every redaction/omission and before/after hashes.
These are modified exports, **not byte-identical Git snapshots** or a general
secret-audit guarantee. Private board configuration is not included.

Git-less source rebuilds report their revision unavailable; they do not acquire
the canonical binary's Git label. Export filtering does not alter either .proto file.
Previous handoff directories, including **78504f1/75972de/702155b/eecff61/bffea24/3f636f4**, are retained unchanged.
The previous 78504f1 manifest and all its payload hashes were rechecked on ONL.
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

33 host and 33 native ARM software suites, 208 Python tests with each binding,
native compiled-metadata and live management-link checks, full
self-trigger ABI 2.0 zero-bias configuration/bookkeeping, five-AFE alignment,
all 40 spybuffer channels, and six telemetry/register regression suites pass.
A native loader check proves use of packaged private libraries and existing OS
libsystemd; all 140 packaging/audit
tests and actual runtime staging pass. MAC/IP, private identity and the original
FE configuration hash were preserved; no automatic server restarts occurred.
Source exports were compared file-by-file with their base Git revisions;
all unlisted files are byte-identical and modified Python/shell examples pass
syntax checks. Known board MAC/IPv4 literals are absent from the handoff.
The exported AFE, kernel/OS, clock and build-metadata clients each pass their
three-request read-only RPC checks from ONL using existing Python 3.9.16,
protobuf 6.33.5 and pyzmq 25.1.2. One additional bookkeeping read confirms the
same qualified process/boot and valid, unchanged applied-configuration hash.
The exported 16-check FPGA-health client also passes four read-only RPCs.
No Python packages were installed or upgraded.

The normal application maintenance restart reloaded the same **3f17f1b**
firmware, ABI 2.0. Its native timestamp and parser-history fields correctly
remain unavailable. No new firmware was flashed. Full zero-BIAS Configure
preceded final policy checks: generator enable 1, selectors 0/0, BIAS/BIASCTRL
zero; the existing FPGA bias-enable bit remains 1, distinct from BIASCTRL.
SC owns the request; the new field only observes the enable register.
Metadata agreed on all 48 maintenance bookkeeping observations, including
32 during Configure (maximum round trip 282.021 ms), and through both live RPC paths. See
[clock and deployment details](DAPHNE-015-host-clock-and-timesync).

Time-service queries and default/opt-in/default peer privacy pass. The board
remains unsynchronized with zero processed NTP packets; offset/age are unavailable.
No NTP or clock-setting changes were made. Successful reporting is not verified UTC.

Still pending: routed ABI 2.1/2.2 firmware, full-stream hardware tests, calibrated
current measurements, Hermes delivery and a complete new image. External
timing remains unready on this local-clock bench. Approved time-source and missing
database/link assignments also remain open. Kernel/OS labels do not prove
installed-rootfs integrity or boot-slot recovery. The 251-row Server Platform
semantic audit is not closed. No overall healthy-board claim.
Health remains **12 PASS / 1 external-timing FAIL / 3 UNKNOWN**. The added PASS
is sampled AFE reset released. Normal Configure reset pulses were retained;
held-reset fault response, the physical reset pin and bias transitions remain unqualified.

No Vivado is needed for this userspace archive. Pending firmware synthesis
still requires the qualified tools and a reachable Cooper build host.

[Build the server and clients](Building-daphne-server-and-clients).
