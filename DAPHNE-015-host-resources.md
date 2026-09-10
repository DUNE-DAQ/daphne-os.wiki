# DAPHNE-015: host resources

Server **3556811** is now deployed. It adds six typed observations to
`SystemStatusSnapshot.host_resources`:

- Board uptime and one-minute load average (not CPU percent).
- Available RAM (`MemAvailable`, not `MemFree`).
- Root filesystem free bytes, unprivileged-available bytes and read-only state.

Each has quality, units, source and acquisition times. Unknown is not zero;
valid observations are not an overall health verdict. Host wall time is unverified.
This covers workbook **I088 and I101–I104**, not the whole workbook.

## What passed?

25 native/ARM C++ suites, 109 Python tests and live RPC freshness checks.
The application restart reloaded the same **3f17f1b / self-trigger ABI 2.0**
firmware. Full zero-bias configuration passed in two AFE orders; all five AFEs
aligned and all 40 spybuffer channels passed capture checks. ADS1261, SFP,
regulator, temperature/service, identity and FPGA-health reporting regressions passed.

CERN MAC/IP, private identity, boot and protection-enable policy are unchanged.
BIAS/BIASCTRL remain zero; no backups were removed or partitions resized.
The sample shows about **23 MiB root space available**, with root writable.
The FPGA-health report still contains external-timing failure and three unknowns.

## Read-only check

Use the [build guide](Building-daphne-server-and-clients) for the Python
environment and matching generated bindings. From `daphne-server/`, with the
existing SSH tunnel forwarding local port 19876 to the board's port 40001:

```bash
python scripts/verify_server_v05.py \
  --endpoint tcp://127.0.0.1:19876 \
  --proto-dir build-petalinux/srcs/protobuf \
  --expected-build-id 0x03f17f1b --mode self-trigger \
  --require-host-resources
```

This checks the new fields; it does not configure, align or restart the board.
The flag must fail against the older server, not accept missing fields as PASS.

The [ONL runtime archive and image pin](DAPHNE-015-qualified-server-runtime)
now also use **3556811**, with native complete-archive and staging checks passing.
ABI 2.1 firmware, full-stream hardware and full-image qualification remain pending.
Detailed evidence and hashes are in `docs/host-resource-verification.md`,
OS commit **57a62c3** (local development branch; not yet pushed).
