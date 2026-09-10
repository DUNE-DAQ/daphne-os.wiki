# DAPHNE-015: tested server runtime

This archived runtime contains server **13bc725** from `DUNE-DAQ/daphne-os`,
with the register fixes. The board now runs the separately
[live-qualified host-resource server **3556811**](DAPHNE-015-host-resources).
Refreshing the complete archive/image pin is pending. Neither application
update is a new firmware or OS image.

## Where is the bundle?

On `np04-onl-004`:

```bash
cd "$HOME/daphne015-server-runtime-13bc725"
sha256sum --check --strict SHA256SUMS
```

Contents: exact server/Hermes/private libraries, redacted test evidence,
prepared packaging/check scripts and OS source snapshot `af3ae0f`.
Its server subtree is identical to the source built at `13bc725`.
No approved MAC/IP or private board configuration is included.
Start with `README.md`; the source archive contains the full staging guide.

## What changed in packaging?

- The source pin now names the tested OS-repository commit, not old daphneZMQ.
- Validation says `native-aarch64`: these tests ran on the actual ARM board,
  not QEMU. Staging checks that record and hashes; it does not rerun tests.
- The source supports ABI 2.0/2.1. Both overlay versions are checked;
  this does **not** qualify new firmware by itself.

## What passed?

24 ARM software suites, 102 Python tests, live self-trigger ABI 2.0 zero-bias
register regression, and a loader check using the packaged libraries.
All 101 packaging tests pass. The board's services, identity and protected
settings remained unchanged during the final loader check.

Still pending: routed ABI 2.1 firmware, full-stream hardware tests, calibrated
current measurements, Hermes delivery and a complete new image. External
timing remains unready on this local-clock bench. No overall healthy-board claim.

No Vivado is needed for this userspace archive. Pending firmware synthesis
still requires the qualified tools and a reachable Cooper build host.

[Build the server and clients](Building-daphne-server-and-clients).
