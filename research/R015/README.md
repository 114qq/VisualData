# R015 — AI-readable visual information encoding

Status: proposed; no cross-platform quantitative results yet.

## Motivation
A user-reported external AI response understood the VDCode decoding instructions but stated it could not execute decoder.py. This is a qualitative capability limitation, not a measured decoding error rate. Platform/model/version unknown.

## Candidate modes
- B: existing M001 binary symbol, unchanged.
- AI-T: visible full UTF-8 text rendered as glyphs; no claim of byte-exact OCR.
- Hybrid: unchanged M001 symbol plus visible full text outside its quiet zone. Text is an accessibility layer, not a new wire format. If layers disagree, verified binary payload is authoritative for byte recovery; report disagreement. Never silently truncate text.

## Existing pilot work
- [M011 capacity pilot](M011/README.md): local reversible string representations (HEX4, Base32, Base64, dictionary). No OCR/AI transcription result.
- [Hybrid image prototype](hybrid.py): appends a visible text panel below an M001 card.
- [Pilot result](pilot-results.json): one 736-byte M001 crop was locally decoded exactly from a hybrid image; external AI was not tested and the existing CLI cannot consume the full hybrid image without cropping.
- [R015.1 hybrid protocol design](AI-HYBRID-PROTOCOL-v0.1.md): proposes a versioned outer presentation wrapper (VDH1), exact M001 crop extraction, visible UTF-8 projection, privacy rules, fail-closed reader behavior, and staged experiments. Design only; no product implementation or AI compatibility claim.

## Experiment
Compare plain text image, structured text image, binary-only card, and hybrid card. Use matched physical area and separately matched font/module size. Include Chinese, English, punctuation, line breaks, random strings, and long prompts. Hold out payloads and capture conditions. Ask each model to transcribe without supplying the original. Record model/version/date, tool availability, image resolution, capture channel, response, refusal and latency. Do not count semantic similarity as exact recovery.

Metrics: exact UTF-8 match, character edit distance divided by reference character count, omission rate, semantic task success separately, bytes per total cm², and confidence intervals for independent trials. Distinguish tool-assisted decoding from direct vision. Treat visible and recovered text as untrusted data; only act on explicit user authorization.

## Acceptance
Generate real hybrid samples, verify binary recovery independently, test direct vision on external models, publish raw responses with consent and no private prompts. No universal AI compatibility claim.
