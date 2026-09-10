# Mezzanine status: deployed and tested without mezzanines

DAPHNE-015 now runs **a23e5a9**, retaining this correction and adding fan
register reporting. See the [v0.6 checkpoint](DAPHNE-015-v0.6-register-checkpoint).
The historical **79f6e5d**, its **46-file ONL bundle** and image pin **cb8958c**
were verified; the qualification below remains scoped to that step.
No mezzanines are fitted.

## What is fixed?

- Voltage/current/power come from one checked, timestamped snapshot.
- Failed, partial or stale samples are unavailable—not old readings or zeroes.
- Alert history survives a failed power-off request. Its timestamp is historical.
- Status queries only read the cache; they cannot clear hardware alerts.
- The CLI rejects unqualified data. GUI logic blanks unavailable values, expires
  old displays and keeps pending command selections unchanged.

Original wire field numbers/types remain. Power flags mean **TCA requests**, not
physical power. Requested settings, checked register configuration and physical
protection are different things. SC-owned BiasEnable is unchanged.

## What passed?

**34 host + 34 actual Kria C++ suites; 240 Python tests per binding set.** Also:
full ARM build, native metadata/help, 140 packaging tests and all 251 workbook
rows preserved. The CLI used a local test server; GUI methods used recording
widgets. Actual Qt rendering/event-loop behaviour is not yet tested.

Native fixtures ran from private RAM. Before/after native board guards match exactly:
same installed process, firmware/runtime/Hermes, network settings and SC state.
No service restart, real mezzanine command or firmware load occurred.

Then the exact executable was deployed through guarded server-only maintenance:

- Firmware/runtime/Hermes, CERN settings and SC enable1 stayed unchanged.
- Before Configure and after regression: 24 read-only exchanges each, all five
  blocks correctly unavailable, actual CLI exit 2. No fabricated zero readings.
- Initial/final full Configure checks: 158 exchanges each, both AFE orders,
  alignment and all 40 spybuffer channels. BIAS/BIASCTRL0; enable1 preserved.
- Bookkeeping, 80 raw ADC samples, temperatures, SFP, regulators, identity and
  health checks pass. Health still has one timing FAIL and three UNKNOWNs.

The first live verifier mistook its own active status read for a busy-board
conflict. Corrected to check the exact request IDs; six fault tests pass.
No server fix or deployment retry was needed. Evidence is sealed in 83 files.

Small commits: `6514092` driver, `97831dc` server/protocol, `79f6e5d` client.

## Runtime handoff and remaining work

The exact packaged-library Kria loader, 142 packaging tests and six exported
ONL clients (42 read-only exchanges) pass. Read the
[bundle instructions](DAPHNE-015-qualified-server-runtime).
Physical readback, metrology and
protection tests require populated hardware. These remain open.

With matching 79f6e5d bindings and an approved forward:

```bash
DAPHNE_BUILD_DIR="$BUILD_DIR" python daphne-server/client/hdmezz_control_v2.py \
  read-status --ip 127.0.0.1 --port 19876 --afe 0
```

No mezzanine: expect unavailable and exit 2. Do not enable absent hardware to
make the response succeed.

[Build instructions](Building-daphne-server-and-clients) ·
[Deployed runtime](DAPHNE-015-qualified-server-runtime).
