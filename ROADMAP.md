# Research roadmap / 研究路线

Stages are evidence gates, not deadlines or language-specific releases.

1. Foundations and models: capacity bounds, entropy, optical channel, prior art (#8, #9).
2. Methods and algorithms: lossless compression (#1), visual symbol comparison (#10), tiled QR baseline (#4), error correction and geometry (#11).
3. Experiments: exact recovery on print/photo/screenshot (#5); report failures, sample counts and uncertainty.
4. Protocol: draft container (#3), security (#6), versioning and test vectors; freeze only after evidence and interoperability.
5. Reference implementations (#2): choose languages as needed; small experimental implementations are welcome earlier.
6. AI interoperability (#7), offline tools and applications; stable v1.0 only after independent compatibility and reproducible tests.

Initial hypothesis: 10–20 KB original text on 10 × 10 cm print. Measure actual compressed payload bytes, area including overhead, exact recovery and latency. This is not a demonstrated result. No mandatory Java/Maven stack.

## 多AI科研协作 / Multi-AI collaboration
[AI统一入口](AGENTS.md) · [科研接力状态](RESEARCH_STATE.md) · [协作协议](collaboration/PROTOCOL.md)。研究不绑定AI供应商；实验必须保留可复现证据，历史报告不等于独立复现。
