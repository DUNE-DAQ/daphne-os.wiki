# DAPHNE-015: clock and time-service reporting

Server **75972de** is deployed and tested. Firmware stays **3f17f1b / ABI 2.0**.

## What does it tell us?

| Reading | Meaning |
| --- | --- |
| Board UTC/Unix time | The OS clock reading, not a guarantee of correct UTC |
| Derived boot time | An estimate that changes if the wall clock is corrected |
| Kernel synchronization | What the kernel reports about its clock discipline |
| Time-service source/offset | Selected peer and historical NTP response, with quality and age limitations |

During qualification the board reported **May 2025**, an **unsynchronized**
kernel and **zero processed NTP packets**. Therefore peer offset and sample age
are **unavailable**, not zero. The clock was not corrected.

A passing verification means **reporting works**, not “the clock is accurate.”
An active time service is not proof of synchronization to an approved source.
Historical samples may have been ignored; rereading one does not make it fresh.
Peer names/addresses are omitted by default. Explicit opt-in is not authorization;
keep the approved restricted transport and do not publish detailed replies.

## Check it

Use the matching source and generated bindings from the
[ONL handoff](DAPHNE-015-qualified-server-runtime). With an approved local SSH
forward on port 44015:

```bash
python3.9 "$SERVER_SOURCE/scripts/verify_host_clock.py" \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir "$MATCHING_PROTO_DIR" \
  --server-source "$SERVER_SOURCE" \
  --expected-server-commit 75972de44150fb164886522ea79592a2cc638a1e \
  --require-timesync-service
```

Set both paths first. This sends one bookkeeping and two ordinary status reads,
without requesting private peer details. It changes neither time nor settings.
Omit the last flag to accept correctly reported service unavailability.

## What passed?

32 host and 32 actual ARM suites, 197 Python tests per binding, live clock and
default/opt-in/default privacy checks, busy bookkeeping and the full zero-BIAS/
five-AFE/all-40-channel regression. The complete runtime's loader and 128
packaging tests also pass. MAC/IP and NTP configuration are unchanged.

The server uses the existing OS `libsystemd`; it is not bundled or replaced.
Python clients need no Vivado or systemd development package. See the updated
[build instructions](Building-daphne-server-and-clients).

Still open: approved source identity, fresh physical NTP/UTC evidence and the
separate FPGA timing/full-stream/new-image qualification. Overall FPGA health
remains **11 PASS / 1 external-timing FAIL / 3 UNKNOWN**.

Detailed evidence and field semantics: `docs/timesync-verification.md` inside
the handoff's OS source archive. The development branch is not a published release.
