# Integrated visual channel / 综合理论模型

Connect [T001–T010](../foundations/README.md) without choosing a programming language.

Payload X → lossless codec C → framed bytes F (optional authenticated encryption) → outer tile code → inner ECC → interleaving → spatial mapper Vθ → physical channel Tz → localization and rectification → classification/erasures → inverse interleaving/ECC → frame verification → decompression → Xhat or failure.

The physical channel includes print transfer, illumination, projective warp, lens distortion, blur, pixel integration, sampling, noise, quantization and digital compression. Order and parameters depend on actual device; use T008 and T009 rather than treating all effects as additive noise. A simulator is a hypothesis.

Define exact recovery indicator I=1 iff decoded bytes equal X. Failure includes wrong output, rejection and no localization. Let Pθ=E[I] under declared distribution of X,z. Let Bθ be net payload bytes after all overhead, A total physical cm². Optimize Bθ/A subject to lower confidence bound on Pθ≥p0 and resource constraints. Distinguish noiseless grid bound, Shannon channel capacity, finite-block guaranteed correction region and measured end-to-end recovery. They are not interchangeable.

Use T003 for complete serialized compression costs; T004 for grid capacity; T005 as QR baseline; T006–T007 for ECC; T008 for MTF/sampling; T009 for geometry; T010 for inference and optimization. T001–T002 establish information-theoretic limits.

Acceptance: exact bytes, offline self-contained, versioned layout, bounded decoding, explicit failure, reproducible manifest. No claim of novelty, capacity or physical reliability yet. See [experimental roadmap](../research/experimental-roadmap.md).
