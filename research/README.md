# Research / 科研管理

Research question → literature → assumptions → mathematical model → candidate methods → pseudocode → reproducible experiment → analysis → conclusion → protocol decision.

Each study records stable ID, hypothesis, references, units, assumptions, derivation, inputs/outputs, algorithm and complexity, dataset provenance/license, device and print settings, versioned experimental implementation, raw measurements, failures, uncertainty, conclusion and limitations. No invented results. Do not commit private prompts or large raw datasets; provide manifests/checksums.

## Stable study IDs
Preserve existing identifiers: R001 compression (#1); R002 QR capacity and R003 reassembly (#4); R004 physical channel (#5); R005 geometry; R006 monochrome; R007 color; R008 error correction; R009 density optimization; R010 AI compatibility (#7). Add R011 capacity model (#9), R012 symbol comparison (#10), R013 prior art (#8), R014 security (#6). Issue numbers are not study IDs.

## Metrics
Original and compressed bytes separately, total physical area including quiet zones, net payload bytes/cm², exact byte recovery with sample count and confidence interval, symbol error rate, latency, device/software versions. Compare matched conditions and report failures. Separate theoretical upper bounds, simulated results and physical measurements.

## Experimental roadmap

See [staged experiments](experimental-roadmap.md) for gates and trial manifest; existing study IDs remain unchanged.


## Current physical-capture gate

[P02.6.6 real print-and-camera protocol](P02.6.6-real-capture-protocol.md) defines the exploratory acquisition matrix, provenance schema, paired decode comparison and privacy rules. The manifest validator is in [A0](A0/validate_real_capture_manifest.py). Software tests have run; the physical capture study has **not** been executed.

## P02.6.7 validation audit

[P02.6.7 report](P02.6.7-schema-validator-audit.md) adds executable Draft 2020-12 schema contract tests and a GitHub Actions workflow. This is implemented-unexecuted until the workflow log is inspected. Schema structure alone does not prove equality of expected/output payload hashes.

## P02.6.8 paired decode result audit

[P02.6.8 report](P02.6.8-paired-result-audit.md) adds a fail-closed paired baseline/preflight result auditor. CI is pending; no real decoder result data is claimed.
