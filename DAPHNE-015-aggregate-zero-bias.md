# Aggregate Configure: the five BIAS values

**Fixed and deployed:** server `53b6566` now applies every supplied AFE BIAS
value, including zero. The existing five-AFE structure was already correct;
the bug was the server's `if (bias != 0)` condition.

```text
AFE IDs: [0, 1, 2, 3, 4]
BIAS:    [0, 0, 0, 0, 0] -> five zero-BIAS commands
```

No new protocol field is needed. Values are matched by AFE ID, not assumed
input order. A present AFE entry with omitted `v_bias` defaults to zero and
now writes zero as well. An absent AFE entry generates no per-AFE BIAS command;
Configure still changes the rest of the requested FE setup. BIASCTRL and the
generator-enable policy are unchanged.

## Tested

- Six C++ tests pass on the workstation and the board. Five distinct values,
  mixed zeros and all zeros were tested in all 120 AFE orderings: **1,800 mock
  BIAS writes**, plus default-zero and invalid-input checks.
- Eighteen Python tests pass. Verifier `df7d441` rejects missing, duplicate,
  nonzero or incorrectly ordered BIAS acknowledgements.
- DAPHNE-015: **153 exchanges pass**, with two direct aggregate requests using
  normal and shuffled AFE order. Both use all BIAS=0 and BIASCTRL=0.
- **No low-level bias-write workaround and no nonzero hardware bias command.**
  Each request reports five zero writes; all five AFEs align and their fresh
  register values match the profile. All 40 channels have usable, unclipped
  spybuffer captures.

Cached codes and command acknowledgements are **not measured bias voltages**.
Nonzero-bias operation, full-stream testing and offset-gain calibration limits
are not qualified by this change.

## Repeat, maintenance only

Use the [client environment](Building-daphne-server-and-clients) and approved
SSH forward. The command applies the full reference setup and leaves every
channel at 2200/x1, trim=0, VGAIN=1700, with BIAS/BIASCTRL codes zero.

```bash
python daphne-server/tests/test_aggregate_zero_bias.py -v
python daphne-server/scripts/verify_aggregate_zero_bias.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B \
  --output-dir /path/to/new-zero-bias-results \
  --apply-zero-bias-configuration
```

The runtime is active, without automatic server restarts. Firmware remains
self-trigger `0x03F17F1B`; restarting the runtime reloaded the same FPGA app.
MAC/IP/network, SSH, service arguments, libraries and boot configuration were
not changed. Protected configuration checksums match.

ONL home: `daphne015-zero-bias-53b6566.tgz` and `.sha256`. Includes the server,
six ARM tests, source, clients/protobuf modules, raw captures, reports and
checksums. Earlier bundles remain intact. Server SHA-256:
`1526187ed92d59cb51f3e46555e04b67fcf78143a4ca0a52c8f17bf3873fec27`.

Small commits: server fix `53b6566`, verifier `df7d441`; application branch
remains local/unpushed. The previous executable is retained on the board at
`/usr/bin/daphneServer.pre-zero-bias-53b6566`.
