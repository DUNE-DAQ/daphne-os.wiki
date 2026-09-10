# Mezzanine status: integrated and native-tested, not deployed

Candidate **79f6e5d** connects the cache to the server and client. DAPHNE-015 and
its ONL bundle still run **fb82e0a**. No mezzanines are fitted.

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

Native fixtures ran from private RAM. Before/after board guards match exactly:
same installed process, firmware/runtime/Hermes, network settings and SC state.
No service restart, real mezzanine command or firmware load occurred.

Small commits: `6514092` driver, `97831dc` server/protocol, `79f6e5d` client.

## Next

Qualify live no-mezzanine replies and the full SC-preserving server-only
regression, then update the runtime/ONL bundle. Physical readback, metrology and
protection tests require populated hardware. These remain open.

After a qualified deployment, with matching bindings and an approved forward:

```bash
DAPHNE_BUILD_DIR="$BUILD_DIR" python daphne-server/client/hdmezz_control_v2.py \
  read-status --ip 127.0.0.1 --port 19876 --afe 0
```

No mezzanine: expect unavailable and exit 2. Do not enable absent hardware to
make the response succeed.

[Build instructions](Building-daphne-server-and-clients) ·
[Deployed runtime](DAPHNE-015-qualified-server-runtime).
