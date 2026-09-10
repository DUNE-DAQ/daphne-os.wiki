# Mezzanine monitoring: driver step, not deployed

Historical driver-step evidence below. The subsequent [integrated candidate
79f6e5d](Mezzanine-status-candidate) now passes native Kria tests, but is not deployed.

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
native tests. Live candidate RPC/regression and deployment are still pending.
The deployed endpoint still uses the old fields. No mezzanines are fitted, so
physical measurements/protection are not qualified by these tests.

DAPHNE-015, the image pin and ONL bundle remain **fb82e0a**. No board changes.
The preceding [calibration readback](Mezzanine-calibration-readback-candidate)
has separate native evidence for de420e0; that evidence does not cover this code.

[Build server and clients](Building-daphne-server-and-clients) ·
[Deployed runtime](DAPHNE-015-qualified-server-runtime).
