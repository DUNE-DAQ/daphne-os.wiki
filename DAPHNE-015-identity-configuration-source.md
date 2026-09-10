# DAPHNE-015: which CERN configuration is ours?

Use the DAPHNE-15-specific set on ONL:
`/nfs/home/marroyav/fddaq-v5.6.0-rc4-a9-1/ehn1-vst-daphne15`.
The plain `pds-dev/configs/vst` files identify board **61**, not 15; adjacent
NP02 files identify **6/7/10**.

The selected application → board → Hermes connection records agree on
**crate 4, slot 1, detector 8**. One Hermes interface has a MAC/IP assignment.
The board management address and sender control host both resolve to the
chosen DAPHNE-015 target. Private network values are not shown here.

## Review commands, without configuring hardware

Extractor commit **`30e8708`**. This creates a private review JSON, not a
deployable configuration. The follow-up [private artifact and server reporting](DAPHNE-015-identity-register-reporting)
are now deployed and tested.
Use ONL's installed `python3.9`, not its default Python 3.6:

```bash
umask 077
identity_review_dir=$(mktemp -d /nfs/home/marroyav/.daphne-identity-review.XXXXXXXX)
python3.9 daphne-server/scripts/extract_oks_identity.py \
  --root /nfs/home/marroyav/fddaq-v5.6.0-rc4-a9-1/ehn1-vst-daphne15 \
  --application-id test-daphne-app \
  --board-object-id daphne_mezz-daphne-15-conf \
  --verify-target NP04-DAPHNE-015.CERN.CH \
  --private-output "$identity_review_dir/identity.json"
```

Run from the application source checkout. Stdout is redacted; JSON is mode
0600 and never overwritten. Do not publish it. Omit `--private-output` for a
summary; omit `--verify-target` to skip DNS. No board commands, network changes
or analog settings are applied. Source/commands are also retained under ONL's
`.daphne-identity-review.XONtRZMq` directory.

The tool reads three explicit files, checks relationships/placement, and keeps
per-value source object/attribute and file hashes. It does not resolve OKS
schema defaults/includes or prove which session is active. DNS agreement is
not live NIC readback or authenticated board identity. Reads are sequential,
not an atomic database transaction. All 21 extractor tests pass locally and
on ONL; all 74 tracked Python tests pass locally.

Still missing: authoritative timing-endpoint and management-MAC assignments,
physical SFP-to-Hermes LinkId mapping, and additional link assignments. These
remain null, not guessed zeroes. `tp_conf` is trigger configuration, **not**
the timing address. Existing CERN-approved MAC/IP settings remain untouched.

Combined input revision SHA-256:
`9dc51032d423353b06373bf65093c464e49c9ec2b0f16c3de5438437f9c86ff2`.
