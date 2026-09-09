# Offset gain: nearby-code sweep

**All 40 channels respond to x2 gain selection.** A small, unclipped sweep
finds x2/x1 slope ratios of **1.934–2.062** (ideal: 2). No further server or
alignment patch was needed. This is functional evidence, not full calibration.

DAPHNE-015; verifier `877caa7`; unchanged server `b631271` and self-trigger
firmware `0x03F17F1B`. The [full FE configuration](DAPHNE-015-offset-gain-verification)
was retained throughout. No resets, alignment or bias writes were sent.

We tested equivalent x1 codes 2200, 2190, 2210, 2180, 2220. Each point uses
x1 → half-code/x2 → original-code/x1, with 1 second settling and 12 waveforms
of 1,024 samples/channel at each setting. No clipping control is used.

| Result | Measurement |
| --- | --- |
| Baselines | 6044.5–8451; no rail samples |
| x1 slope | 18.99–21.155 ADC counts per DAC code |
| x2 slope | 38.03–42.12 ADC counts per DAC code |
| Repeat A | Within 11 ADC counts |
| Same 164-count criterion at every point | **36/40 pass** |

Remaining differences, B minus A:

| Channel | ADC-count range |
| --- | --- |
| 15 | +224…+246 |
| 19 | +226…+248.5 |
| 36 | +179…+203.5 |
| 38 | −181…−149 |

Channel 38 was already borderline and exceeds the criterion at some levels.
The earlier 37/40 single-point result remains recorded; this broader sweep
is not relabelled as an all-channel pass. Differences correspond locally to
roughly 7–13 x1 DAC codes on these channels, not thousands of DAC codes.

The [AD5327 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5307_5317_5327.pdf)
specifies nonzero analog errors. However, this test includes the whole analog
chain: it does not identify a defective component or certify DAC specifications.
No automatic per-channel compensation was added. The 164-count criterion is
our engineering check, not a detector calibration requirement.

## Repeat after full initialization

Use the [client environment](Building-daphne-server-and-clients) and approved
SSH forward. The verifier checks the reference AFE registers and zero-valued
BIAS/BIASCTRL command caches before writes; a mismatched setup aborts.

```bash
python daphne-server/scripts/verify_offset_gain_spybuffer.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --afes 0 1 2 3 4 --waveforms 12 --samples 1024 \
  --sweep-equivalent-codes 2200 2190 2210 2180 2220 \
  --settle-seconds 1 --tolerance-adc 164 \
  --output-dir /path/to/new-sweep-results --apply-offsets
```

The board finishes at **2200/x1**, including a final waveform capture.
BIAS and BIASCTRL cached commands remain zero; these are not measured voltages.
AFE registers, running server, network/SSH/firmware settings and MAC/IP remain
unchanged. Fifteen hardware-free verifier tests pass.

Saved in ONL home: `daphne015-offset-sweep-877caa7.tgz` and `.sha256`.
It contains raw captures, the report, source/client and protobuf modules.
602 protocol exchanges; exit 2 means the comparison did not fully pass,
not an execution failure. Earlier bundles remain intact.

The subsequent [aggregate zero-BIAS correction](DAPHNE-015-aggregate-zero-bias)
is now deployed and tested, with generator-enable policy unchanged. This page
preserves the earlier offset sweep's measurements and server provenance.
