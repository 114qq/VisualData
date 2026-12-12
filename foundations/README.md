# Scientific foundations / 科学基础

| Topic | Core principle | Research question |
|---|---|---|
| Information theory | H(X) = -Σ p(x) log₂ p(x) | What redundancy can lossless compression remove? |
| Coding theory | Minimum distance d; correct up to floor((d-1)/2) symbol errors | What redundancy is required? |
| Geometry | Homogeneous coordinates and planar homography | How can a tilted planar image be rectified? |
| Optics | Point spread function, sampling, noise | What symbol size remains distinguishable? |
| Color science | Color spaces, calibration, class separation | Which colors survive print and illumination? |
| Statistics | Binomial recovery estimates and uncertainty | How reliable is exact recovery? |
| Cryptography | AEAD, KDF, signatures | How to protect confidentiality and authenticity? |
| Optimization | Constrained multiobjective search | How to trade density against reliability? |

Entropy is an expectation under a source model, not a guaranteed compressed size for every message. Distance bounds assume the specified code and error model. See [references](../references/README.md). Each topic is a starting point, not a completed literature review.

## T-series curriculum / 科学知识体系

| ID | Topic / 主题 | Prerequisites | Status |
|---|---|---|---|
| T001 | [Information, bits and entropy / 信息、比特与信息熵](T001-information-bits-entropy.md) | Basic probability, logarithms | Tutorial drafted |
| T002 | [Shannon information theory and channel capacity / 香农信息论与信道容量](T002-shannon-channel-capacity.md) | T001 | Tutorial drafted |
| T003 | [Lossless compression / 无损压缩数学原理](T003-lossless-compression.md) | T001 | Tutorial drafted |
| T004 | [Spatial visual information representation / 视觉信息空间表达](T004-spatial-visual-information.md) | T001, T002 | Tutorial drafted |
| T005 | [QR encoding and decoding / 二维码编解码原理](T005-qr-encoding-decoding.md) | T004, T006, T007 | Tutorial drafted |
| T006 | [Finite fields and polynomials / 有限域与多项式](T006-finite-fields-polynomials.md) | Basic algebra | Tutorial drafted |
| T007 | [Reed–Solomon error correction / RS纠错原理](T007-reed-solomon.md) | T002, T006 | Tutorial drafted |
| T008 | [Image sampling and optical resolution / 图像采样与光学分辨率](T008-image-sampling-optical-resolution.md) | T004 | Tutorial drafted |
| T009 | [Projective geometry and rectification / 透视投影与几何校正](T009-projective-geometry-rectification.md) | Linear algebra, T004 | Tutorial drafted |
| T010 | [Capacity and reliability optimization / 容量与可靠性优化](T010-capacity-reliability-optimization.md) | T002, T004, T007–T009 | Tutorial drafted |

IDs are stable, not a strict reading order. Suggested sequence: T001, T002, T003, T004, T006, T007, T005, T008, T009, T010. Each tutorial includes definitions, assumptions, derivations, worked examples, project relevance, research questions and references. Drafted does not mean peer reviewed or experimentally validated. No programming language is required.

All ten tutorial drafts are now present. Next: [integrated model](../models/end-to-end-visual-channel.md) and [experimental roadmap](../research/experimental-roadmap.md).
