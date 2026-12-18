# Experimental roadmap / 后续实验研究路线

Theory tutorials are drafted; experiments remain open. Preserve existing R IDs from research/README.md. No language requirement. Use existing printer/phone if available, otherwise begin with digital tests and record equipment limitation.

| Stage | Existing studies | Deliverable and gate |
|---|---|---|
| E1 | R001,R002,R003,R013 | Licensed/synthetic corpus, compression bytes, QR capacity and tiled exact round-trip, prior-art audit; independent reader checks |
| E2 | R004,R005 | Calibrated ruler/edge/grid print, camera metadata, synthetic homography ground truth, held-out reprojection and MTF; record all captures |
| E3 | R006,R007,R012 | Binary/gray/color candidate confusion matrices at matched area, pitch and capture conditions; no winner until measured |
| E4 | R008 | ECC test vectors, boundary errors/erasures, burst and tile loss, miscorrection/integrity checks |
| E5 | R009,R011 | Frozen candidate search, Pareto frontier, independent validation with confidence bounds |
| E6 | R010,R014 | AI tool interoperability, exact bytes, untrusted prompt handling, threat model and bounded decoding |

Proposed pilot: 10×10 cm total, pitch 0.3/0.5/0.7/1 mm, angles 0/30/60°, normal and low light, independent print/capture repeats; screen capture separately. Pilot estimates failure modes, not certification. Freeze target (illustrative 99% exact recovery), distribution, sample size and latency limits before confirmatory tests. At zero failures 299 independent trials needed for one-sided 95% exact lower bound ≥99%; per-stratum or multiple comparisons may need more. Do not count crops as independent.

Manifest fields: study ID, trial ID, payload hash/length/license, encoder/decoder revision, layout and ECC parameters, physical area, printer/paper/scale, device/lens/exposure/distance/angle/light, raw image hash, processing, random seed, success, failure stage, symbol errors/erasures, latency, notes. Keep private or large raw files out of Git; publish reproducible manifests and permitted samples.

Deliverables: theory → pseudocode → test vectors → reproducible implementation of choice → simulation → physical evidence → protocol decision. Record negative results. No experiments executed in this roadmap.

## E3 initial pilot

[M001/M002 pilot plan](M001-M002-pilot-plan.md) specifies mapping tests, simulation, physical capture and held-out validation. No results yet.

## E3 color and shape extension

[M003/M004 pilot](M003-M004-pilot-plan.md) extends matched comparisons to C4/C8 and S4, with calibration and topology diagnostics. No results yet.

## E3 orientation and texture extension

[M005/M006 pilot](M005-M006-pilot-plan.md) adds axial orientation and spatial frequency candidates, sampling and residual rotation sweeps. No results yet.

## E3/E4/E5 hybrid and multiscale extension

[M007/M008 pilot](M007-M008-pilot-plan.md) adds joint color-shape confusion, independent layered ECC, progressive prefix recovery and matched-area baselines. No results yet.

## M-series completion and autonomous experiments

[M009/M010 pilot and A0–A6 gates](M009-M010-pilot-plan.md), [candidate evaluation matrix](../methods/evaluation-matrix.md). All ten drafts complete at D0; start with independent digital vectors and M001/QR baseline before physical comparisons. No experiments executed.

## A0.1 actual digital computation

[A0 specification](A0/README.md), [digest fixtures](A0/vectors.json), [run results](A0/results.md). 24 clean round trips and six negative tests passed; independent implementation, RS correction and QR baseline pending. A0 gate partial; earlier no-experiment statements describe prior stages. No physical tests.

## A0.2 update
[RS correction experiments](A0/A0.2.md) — 224/224 within-radius corrections, 2 integrity rejections, 3 QR smoke tests. A0 remains partial pending full independent decoder and corrective matrix integration.

## A1.1 update
Known-boundary corrective matrix integration and fixed structure checks executed: 24/24 clean matrices, 6/6 within-radius cases, 2 fixed rejection cases, 32/36 digital image cases. See [A1.1 pilot](A0/A1.1.md). Independent complete decoder and arbitrary scene geometry pending; gate partial.

## A1.2 pilot
[Scene geometry](A0/A1.2.md): 14/16 exact synthetic scene recoveries; blur failures retained. Partial gate; natural backgrounds, robust fitting and local calibration pending.

## A1.3 pilot
[Robust channel development](A0/A1.3.md): A12 6/8, revised A13 7/8, QR 7/8, initial A13 0/8. Partial; held-out, physical and matched-density experiments pending.


## P02.6.6 real print-and-camera preregistration

[Protocol and capture manifest](P02.6.6-real-capture-protocol.md) plus [handoff](P02.6.6-handoff.md). The 48-condition matrix is planned only; physical capture is not yet executed. Keep raw images outside Git and validate the real manifest before decoding.

## P02.6.7 schema and validator audit

[P02.6.7 audit report](P02.6.7-schema-validator-audit.md) records the schema/validator edge cases and adds a reproducible CI test path. Wait for actual Actions logs and independent clean-clone reproduction before promoting software-validation evidence. Physical capture remains unexecuted.

## P02.6.8 paired result integrity gate

[P02.6.8 paired-result audit](P02.6.8-paired-result-audit.md) requires exact expected/output digest equality, complete baseline/preflight pairs and fail-closed handling of discordances. Await CI and independent review before using real study outputs.
