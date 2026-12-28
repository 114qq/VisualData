# VisualData

**VDCode (Visual Data Code) — Make images carry information.**

VDCode is the name of our experimental visual encoding family. [Naming announcement](ANNOUNCEMENT.md).

**Open research on visual information encoding and transmission**

[中文文档](README.zh-CN.md)

VisualData studies how complete digital payloads can be represented by visible patterns and recovered after printing, photography, screenshots or copying, without a central server. AI prompt sharing is the first application; arbitrary files and paper archives are longer-term applications.

## Decode VDCode

See the [AI decoding guide](AI-DECODE.md). Clone the repository, install `requirements-decoder.txt`, and run `python decoder.py image.png`. Generate a labeled card with `python make_vdcode.py prompt.txt card.png`. The new CLI and card generator are experimental; runtime acceptance tests are pending.

## Research question
How much information can be recovered exactly per unit of physical area, under specified channel conditions and reliability constraints?

## Research map
- [Foundations](foundations/README.md): information theory, coding, optics, color and statistics.
- [Models](models/README.md): capacity, physical channel and optimization.
- [Methods](methods/README.md): candidate visual representations and fair comparisons.
- [Algorithms](algorithms/README.md): language-neutral encoding and decoding, pseudocode and limitations.
- [References](references/README.md): literature and standards to investigate.
- [Research practice](research/README.md), [roadmap](ROADMAP.md), [draft protocol](specification/overview.md).

Principles → models → methods → algorithms → experiments → specification → reference implementations → applications. Small experimental programs may be written at any stage. No programming language is normative.

## Status
Experimental research, not a stable standard. Capacity and recovery targets are unverified. General multimodal AI cannot be assumed to decode arbitrary visual codes; a compatible decoder may be required. Start with a standard tiled QR baseline, not an assumption that a new symbol is superior.

License: Apache-2.0. See [contributing](CONTRIBUTING.md).

## Multi-AI research collaboration
Start with [AGENTS.md](AGENTS.md), [research state](RESEARCH_STATE.md) and [collaboration protocol](collaboration/PROTOCOL.md). Research is provider-neutral; use evidence-backed handoffs and independent reproduction.

## AI-assisted engineering
For product features, bug fixes, and idea assessment, follow the provider-neutral [AI development workflow](.specify/README.md), [project constitution](.specify/memory/constitution.md), and [feature-specification guide](specs/README.md). This complements the existing research protocol; it does not replace it.
