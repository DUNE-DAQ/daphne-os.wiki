# Mezzanine monitoring: historical driver step

Historical driver-step evidence below. The subsequent [integrated candidate
79f6e5d](Mezzanine-status-candidate) is deployed, with native Kria and live
no-mezzanine/full regression tests passing. Its exact runtime/pin/ONL handoff is verified.

Commit **6514092** adds a single per-block cache. A failed or stale acquisition
cannot look like a valid old voltage/current reading. Control attempts invalidate
it before hardware changes; bad calibration/settings prevent scaled data being
published as GOOD.

Alert history is separate: retain an alert even if removing power requests fails.
Keep its original hardware-read timestamp while latched. Reading status from the
cache never clears hardware alerts. Existing alert-driven power removal remains;
this adds no general shutdown policy and does not change SC-owned BiasEnable.

**Passed:** 34 clean host C++ suites (33 driver cases), 222 Python tests per
generated binding set, full AArch64 cross-build and 140 packaging tests. Failures,
short reads, stale/bad times, wrong settings, failed protective writes and
concurrency are tested with a fake bus. **Not yet run on the Kria.**

**Follow-up:** server 97831dc and client 79f6e5d connect the cache and pass combined
native and live no-mezzanine/full regression tests. The deployed endpoint uses
the new quality/presence contract. No mezzanines are fitted, so
physical measurements/protection are not qualified by these tests.

During this historical driver-only phase DAPHNE-015, the image pin and ONL bundle
remained **fb82e0a**. Only the later integrated 79f6e5d executable was deployed.
The preceding [calibration readback](Mezzanine-calibration-readback-candidate)
has separate native evidence for de420e0; that evidence does not cover this code.

[Build server and clients](Building-daphne-server-and-clients) ·
[Deployed runtime](DAPHNE-015-qualified-server-runtime).
