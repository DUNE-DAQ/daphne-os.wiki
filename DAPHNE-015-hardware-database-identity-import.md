# Import timing and management-MAC assignments

The CERN VST configuration supplies placement and one Hermes network assignment.
Its matching release schema has no timing-endpoint or management-MAC field on
`DaphneV2BoardConf`. `tp_conf` is not a timing address.

Tool **0c9d1b7** can now add those two fields from an approved hardware-database
`daphne.board-config` v1 export. It checks the selected asset, expected file hash,
authorization and agreement with the preserved MAC/IP. It does **not** change
network/timing settings, query a database or install the resulting artifact.

## Where and how

On `np04-onl-004`, the owner-only tool directory and all eight file checksums
are verified. It is separate from the existing runtime bundle:

```bash
cd "$HOME/daphne015-identity-import-0c9d1b7"
sha256sum --check --strict SHA256SUMS
python3.9 daphne-server/scripts/prepare_identity_assignment.py --help
```

Read `README.md`. In a Python environment with compatible protobuf, use the
original [private artifact preparation](DAPHNE-015-identity-register-reporting)
parameters, point `--proto-dir` to this directory's `protobuf`, and add:

```text
--hardware-db-config /private/path/board-config-v1.json
--hardware-db-asset-id <explicit-approved-asset-id>
--hardware-db-sha256 <expected-export-sha256>
```

All three options are required together. Timing must be a 16-bit `0x` hex value;
explicit zero is supported. Output is a new mode-0600 file; stdout is redacted.
Placement/Hermes provenance and the preserved baseline remain unchanged.
Do not edit `authorized`, substitute an example, or guess an address.

## What passed, and what is still missing?

137 Python tests with both binding sets. The unchanged C++ loader accepts
zero/ordinary/maximum-address artifacts and rejects bad provenance on both
x86 and native ARM. These are synthetic tests, not real database assignments.
The installed identity, server, services and network settings were unchanged.

We still need the approved DAPHNE-015 database record/export. Hash matching is
not authentication; SOM identity and physical Hermes connector/LinkId mapping
are not established by this importer. No server/firmware rebuild is needed to
report these fields once a real artifact has been validated and installed.
