# DAPHNE-015: responsive server bookkeeping

The server now answers “are you alive, and are you configuring?” while a hardware
command runs. Hardware commands still run one at a time.

Server source: `d0e6e1f`; test client: `e1e059c`; qualification: `740d865`.
Firmware is unchanged: self-trigger ABI 2, build `0x03F17F1B`.

## New fields, in plain language

- **Heartbeat:** the request-handling loop is making progress. Not FPGA health.
- **In progress:** which task/request is currently configuring the board.
- **Last result:** success, rejection before writes, or failure after writes.
- **Applied hash:** fingerprint of the successfully executed full configuration
  and selected hardware readbacks. Equivalent AFE order gives the same hash.
- **Valid:** no known local operation has invalidated that evidence. Direct
  writes/resets invalidate it; restart starts without valid evidence. This does
  not prove analog calibration or detection of every external reset.

Use request **326**, response **327**, carrying `ReadServerStateRequest` and
`ServerState`. Ordinary SystemStatus (324) still queues behind hardware work.
Clients must check `ControlEnvelopeV2.transport_error` before decoding payloads.
Use monotonic timestamps with process/boot IDs: the board wall clock is unverified.

## Repeat the check

Use the [build guide](Building-daphne-server-and-clients), matching Python
protobufs, and the approved SSH forward. This invocation is read-only:

```bash
python daphne-server/scripts/verify_server_bookkeeping.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B
```

For the maintenance test, add `--apply-zero-bias-configuration`. It applies the
full FE profile twice, tests rejection and direct-write invalidation, and leaves
BIAS=0, BIASCTRL=0, offset=2200/x1, trim=0 and VGAIN=1700. Existing enable policy
is retained. Restore full FE configuration after a runtime restart, before alignment.

## What passed

13 native and 13 on-board ARM C++ suites; five new Python tests. Live Configure
remained observable (16 samples and three heartbeat advances per run); maximum
round trip was 267 ms over the CERN path. Reordered equivalent configurations
produced the same hash. Invalid requests preserved valid evidence; a direct write
invalidated it. The subsequent 153-exchange regression passed both AFE orders,
alignment, fresh registers and four captures on every channel. Carrier/service
checks passed another 16 exchanges. No automatic server restart occurred.

This does not qualify full-stream operation, external timing or analog accuracy.
Restart/fault-injection state tests were hardware-free, not board power faults.

## Files

ONL-home application bundle: `daphne015-bookkeeping-d0e6e1f.tgz` (not a boot image).
It includes the candidate, 13 ARM tests, matching protobufs, committed source,
clients, qualification reports, raw captures and checksum manifests. Runtime
libraries are unchanged. Previous binary:
`/usr/bin/daphneServer.pre-bookkeeping-d0e6e1f`.

Server SHA-256:
`c0f28a628c9cab628c8d3acd92585de3e420df7399e5aebcf5732ee2fe65abe4`.
All eight protected network/SSH/firmware-selection/board-env files retained their
checksums. No MAC, IP, DHCP, population or generator-enable change was made.
