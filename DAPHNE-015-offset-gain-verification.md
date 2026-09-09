# Offset gain: full-configuration check

Follow-up: the [unsaturated local sweep](DAPHNE-015-offset-gain-sweep) confirms
approximately doubled slopes on all 40 channels; 36/40 meet the same baseline
criterion across five points. The results below preserve the earlier full
configuration and single-point comparisons.

**Full configuration first: all five AFEs now align, including AFE0.**
No alignment code was changed. DAPHNE-015 runs the offset-gain server fix
`b631271`, with unchanged self-trigger firmware `0x03F17F1B`.

BIASCTRL and all five BIAS codes were explicitly written to **0** before full
Configure. The server used in these runs skipped aggregate `v_bias=0` writes.
That is now [fixed and deployed](DAPHNE-015-aggregate-zero-bias); the new
dedicated test verifies aggregate zero writes without this workaround.
The existing generator-enable policy was retained; enable is distinct from a
nonzero BIASCTRL request. No nonzero bias was requested.

## Results

All 40 channels were captured: 12 waveforms × 1,024 samples per setting,
14-bit offset-binary output. A = 2200/x1; B = 1100/x2.

| Test | A/B difference | Repeat A | Criterion |
| --- | --- | --- | --- |
| Full Configure + alignment at every setting | −161.5…+238 counts | +76…+135.5 | 34/40 pass |
| Initialized FE, offset-only, control before repeat | −162.5…+236 | +172…+231.5 | 0/40 pass; 37/40 satisfy A/B alone |
| Initialized FE, A → B → A, then control | −159…+236 | −3.5…+5.5 | **37/40 pass** |

The 1100/x1 control clips at zero. Putting it after A/B/A avoids contaminating
the repeatability check with recovery from that excursion. Earlier runs remain
in the evidence bundle; the 164-count (~1% ADC-span) criterion was not relaxed.

Final exceptions: channels **15, 19, 36**, with differences **235, 236, 196.5**
counts. Worst difference: **1.44% of ADC span**. A/B/A captures are distinct
and unclipped, with noise 1.69–2.45 counts RMS. The software path works, but
the remaining analog differences are not explained or calibrated away.
Next diagnostic: an unsaturated offset sweep or direct DAC measurement.

The earlier “32 channels within 2 counts” result lacked full FE configuration
and is **superseded**, not a qualification of normal configured operation.

## Repeat it

Maintenance only. Use the [client environment](Building-daphne-server-and-clients),
corrected client `8da57ac`, and an approved SSH forward. First initialize fully:

```bash
python daphne-server/tests/test_offset_gain_spybuffer.py -v
python daphne-server/scripts/verify_offset_gain_spybuffer.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --afes 0 1 2 3 4 --waveforms 12 --samples 1024 \
  --tolerance-adc 164 --output-dir /path/to/new-full-results \
  --apply-offsets --configure-zero-bias
```

Full profile: trim=0, VGAIN=1700, PGA=24 dB, LPF=10 MHz, LNA=12 dB,
clamp=1.15 Vpp, both integrators disabled. Complete requests and fresh AFE
register checks are recorded in `summary.json`.

Then repeat with another new output directory and **without**
`--configure-zero-bias`: this only changes offsets and triggers captures, plus
identity/register reads. Current sequence is A/B/A, then control; a final
write leaves every channel at **2200/x1**. Exit 2 means the comparison did not
fully pass, not a communication failure. All three recorded runs exited 2.

Final BIAS/BIASCTRL cache values are zero; these are requested DAC codes,
**not measured voltages**. The runtime remains active, without automatic
server restarts. Protected MAC/IP/network, SSH and firmware settings match
their original checksums. No OS image or new firmware file was flashed in
this server-update step; starting the runtime reloaded the same FPGA app.

## Saved evidence

ONL home: `daphne015-offset-fullconf-8da57ac.tgz` and its `.sha256` file.
It includes the server, six ARM tests, source, Python protobuf modules, all
three raw capture sets, detailed reports, commands and internal checksums.

```bash
sha256sum -c daphne015-offset-fullconf-8da57ac.tgz.sha256
tar -xzf daphne015-offset-fullconf-8da57ac.tgz
cd daphne015-offset-fullconf-8da57ac
sha256sum -c SHA256SUMS
```

Server SHA-256:
`ad15adf71cb02e62a83911f946f3ae2f95d98ae41ebd14f49733c3c4d5cee1c5`.
Six C++ tests pass on host and board; ten hardware-free Python tests pass.
Main application commits remain local on `fix/server-v05-register-coverage`.
