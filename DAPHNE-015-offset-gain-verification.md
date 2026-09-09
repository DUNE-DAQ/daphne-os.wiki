# Offset gain: analog check

**Confirmed on 32 channels:** offset 2200 at gain x1 and offset 1100 at gain x2
produce effectively the same spybuffer baseline on DAPHNE-015.

| Check | Result |
| --- | --- |
| Difference between equivalent settings | At most 2 ADC counts |
| Return to 2200/x1 | Reproduced within 1 count |
| 1100/x1 control | Baseline moved by 11–31 counts |
| Waveform noise at 2200/x1 | 2.73–6.04 counts RMS |

Each setting used 12 waveforms of 1,024 samples/channel. No clipping; captures
were distinct. AFEs reported two's-complement output: raw 16383 means −1,
as specified in the [AFE5808A register map](https://www.ti.com/lit/ds/symlink/afe5808a.pdf).
Registers 2, 4 and 51 were unchanged before/after.

Scope: board AFEs 1–4, channels 8–39. AFE0 failed capture alignment and was
excluded. Tested channels were left at **2200/x1**; no trim, PGA, bias/HV or
network changes were requested. FPGA delay/bitslip alignment was performed.

This exercised the existing low-level offset command on server `c267a6c`,
self-trigger firmware `0x03F17F1B`. It validates the gain interpretation, not
the new aggregate Configure handler end-to-end. That fix is not yet deployed.
Test client: `2f7fa3e`; report: `195cb1d`, local development branch.

With the [client environment](Building-daphne-server-and-clients) and approved
SSH forward ready, after verifying alignment:

```bash
python daphne-server/scripts/verify_offset_gain_spybuffer.py \
  --endpoint tcp://127.0.0.1:44015 \
  --proto-dir /path/to/arm-build/srcs/protobuf \
  --expected-build-id 0x03F17F1B --mode self-trigger \
  --afes 1 2 3 4 --waveforms 12 --samples 1024 \
  --tolerance-adc 164 --output-dir /path/to/new-results --apply-offsets
```

Maintenance only: the command changes offsets and finishes at 2200/x1. The
164-count tolerance is a comparison criterion, not a calibration specification.
Raw samples and detailed per-channel statistics are retained in the test bundle.
