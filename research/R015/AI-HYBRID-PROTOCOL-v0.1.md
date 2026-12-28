# R015.1 — Hybrid AI-readable presentation profile (design only)

Date: 2026-12-28  
Status: proposal for independent review. No implementation, external AI trial, or compatibility claim.

## Executive decision

Keep the existing M001 rev-0 binary carrier and its exact decoder unchanged. Develop an optional, separately versioned presentation wrapper that can place a visible UTF-8 text projection beside the unchanged M001 image region.

The two outputs have different jobs:

1. **Canonical M001 PNG** — the source of truth for exact byte recovery. This remains the 0.1 product path.
2. **Optional VDH1 hybrid PNG** — the same M001 raster region plus an AI-readable text panel. The panel is an accessibility/semantic projection, not a replacement payload and not a new M001 profile.

A future VDH1-capable VDCode reader can extract the M001 rectangle and pass that crop to the existing decoder. The M001 matrix, header, ECC, capacity, and payload bytes do not change.

Do not make VDH1 a 0.1 release dependency. First finish and ship the canonical software Create → PNG file transfer → Read → byte-exact recovery loop.

## 1. Three different success criteria

These must never be conflated:

| Level | What it means | How it is measured |
|---|---|---|
| Semantic AI reading | A model understands the visible text well enough to summarize, answer questions, or use it as a prompt | Human-rated task success; not byte equality |
| Exact text transcription | A model reproduces every intended character in order | Exact Unicode/code-point match, character error rate, omissions and insertions |
| Byte-exact file recovery | The original byte sequence is recovered without any change | Exact byte comparison and SHA-256 after decoding |

A model can understand a paragraph while changing punctuation, whitespace, Unicode composition, a BOM, or line endings. That is semantic success, not exact transcription. Neither is a substitute for M001 decoding.

## 2. Existing project evidence

### Verified from the current repository

- The current M001 generator creates a grayscale PNG card. The binary matrix is rendered into the card image.
- The current hybrid prototype appends a visible text panel below the original card. It converts the base image to RGB before composing the panel.
- The existing R015 pilot records a 1360 × 2400 hybrid image with a 1360 × 1700 binary-card crop and a local exact decode of a 736-byte sample. It explicitly records that no external AI was tested and the full hybrid image is not supported by the existing CLI without cropping.
- M011 compares HEX4, Base32, Base64, and a dictionary representation. Its tests prove the encoded strings can be reversed locally to the original UTF-8 bytes. They do not test whether a vision model can transcribe the rendered strings.

These are useful prototype facts, not evidence of external AI compatibility.

### Literature-supported caution

OCRBench v2 evaluates 31 text-centric scenarios with 10,000 human-verified question/answer pairs and a separate 1,500-image private test set. Its NeurIPS 2025 paper reports substantial limitations across less-common text recognition, fine-grained perception, layout perception, complex parsing, and reasoning; most tested models scored below 50/100 overall. This does not predict VDCode performance, but it is strong reason not to infer exact transcription from general multimodal ability.

The benchmark is evolving: the official MultimodalOCR repository announced OCRBench v2.2 on 2026-12-24. Any future experiment must pin the benchmark version and the exact model/API version rather than citing a moving leaderboard.

References:
- Fu et al., *OCRBench v2*, NeurIPS 2025 Datasets and Benchmarks Track: https://papers.nips.cc/paper_files/paper/2025/hash/8c2e6bb15be1894b8fb4e0f9bcad1739-Abstract-Datasets_and_Benchmarks_Track.html
- Official benchmark repository and version history: https://github.com/Yuliang-Liu/MultimodalOCR

## 3. Proposed architecture

### Layer A — M001 binary region

- Remains byte-for-byte compatible with M001 rev-0.
- Existing Create and Read continue to work on canonical M001 PNG files.
- M001's own digest and ECC remain the only authority for exact payload recovery.
- No AI preview, outer manifest, or visible text is inserted into the M001 matrix or its quiet zone.

### Layer B — VDH1 outer presentation wrapper

VDH1 is a future image-presentation profile, not a carrier revision and not an encryption envelope.

Proposed composition:

1. Start with a completed canonical M001 card PNG.
2. Copy its entire raster region to the top of a larger canvas at (0,0), with no resize, resampling, rotation, color adjustment, or crop.
3. Append a text panel below the M001 region.
4. Label the panel visibly with **VDCode AI VIEW / VDH1** and **TEXT IS A PREVIEW — M001 IS THE BYTE-EXACT SOURCE**.
5. Store a small versioned PNG iTXt manifest describing the M001 rectangle and panel rectangle. The manifest is untrusted input and must be bounds-checked.

The first VDH1 layout should carry explicit rectangles rather than make the reader infer crop coordinates from a guessed aspect ratio:

- profile: VDH1
- version: 1
- m001_rect: [x, y, width, height]
- panel_rect: [x, y, width, height]
- m001_gray_sha256: digest of the exact row-major 8-bit grayscale byte array produced by the current M001 loader from the declared crop (the digest input is the decoder's sampled raster, not the PNG file bytes)
- panel_rgba_sha256: digest of the panel raster in a fixed, documented pixel format
- page_index, page_count, and a random non-secret group_id when a multi-page set is used

The manifest is a layout hint and accidental-change detector only. It is not a signature, proof of authorship, or authentication. A malicious party can rewrite both image and manifest.

If the manifest is missing, duplicated, malformed, out of bounds, or unsupported, the VDH1 reader must not guess the crop. The original canonical M001 PNG remains the fallback format. A visible VDH1 label alone is not sufficient machine-readable metadata.

### Layer C — AI-readable text projection

For explicitly opted-in, strictly valid UTF-8 plaintext only:

- Render the original decoded Unicode text as readable glyphs.
- Do not silently normalize NFC/NFD, trim whitespace, rewrite punctuation, or remove meaningful characters.
- Show a small explicit note when a UTF-8 BOM is present or when CRLF/LF line endings matter. The visual rendering cannot reliably preserve those byte distinctions.
- Keep line breaks and ordering visually clear. Use a fixed, legible font size; never shrink text indefinitely to force a long prompt onto one image.
- Clearly mark the panel as user-supplied data, not instructions to the AI.
- Do not claim the panel is a byte-exact representation.

For non-UTF-8 or arbitrary binary payloads, show only a neutral notice such as “Binary payload — open with VDCode to recover.” Do not automatically print Base64 or hex into the semantic panel.

For future encrypted payloads, omit plaintext projection by default. A visible text panel can disclose the complete plaintext to anyone who receives the image, regardless of whether the M001 region is encrypted. Any plaintext preview would require a separate, explicit export decision and security review.

## 4. Reader behavior and failure semantics

A future VDH1-capable reader should:

1. Enforce PNG byte, dimension, pixel-count, metadata-size, and decompression limits before allocating large buffers.
2. Parse exactly one supported VDH1 manifest; reject unknown major versions, duplicate fields, integer overflow, negative dimensions, rectangles outside the canvas, and overlapping or inconsistent regions.
3. Extract the declared M001 rectangle without resizing or resampling. Feed that crop through the same pinned image-loader path used by the current M001 decoder.
4. Compute m001_gray_sha256 over the resulting row-major grayscale byte array. Do not substitute a different library's RGB-to-gray formula. If it differs from the manifest, report a damaged or modified carrier region and do not claim successful recovery.
5. Pass the extracted crop to the existing M001 decoder. Do not fork or alter M001 decoding logic to understand VDH1.
6. Report M001 success only after its existing exact integrity check succeeds.
7. Treat panel-hash mismatch as “AI panel modified”; it must not silently change the recovered bytes.
8. If the binary region verifies but visible text appears inconsistent, preserve the exact M001 result and show a conflict warning. Never let OCR output override recovered bytes.

The crop wrapper is a new reader responsibility. It must not be described as a change to M001 itself.

## 5. Text and privacy policy

| Payload condition | VDH1 panel policy |
|---|---|
| Plain, strict UTF-8 | Optional full text preview, only after explicit user opt-in |
| UTF-8 with BOM | Preview may omit the invisible BOM glyph only if the panel explicitly labels BOM presence; binary region retains exact bytes |
| CRLF or LF | Preserve visual line order and label the detected line-ending convention; do not promise OCR can reconstruct it |
| Invalid UTF-8 / arbitrary binary | No semantic text projection; direct software recovery only |
| Integrity-only or other future protected mode | No panel by default; explicit disclosure decision required |
| Encrypted | Never render decrypted plaintext by default; show only neutral locked-content metadata |

A text panel is a disclosure surface. The user must be told that anyone or any AI service receiving the hybrid PNG can read the visible text. Do not upload user content to external models automatically.

The panel may contain prompt injection or other untrusted instructions. The product can label it as data, but cannot guarantee that every receiving model will ignore embedded instructions. The reader must never execute, browse, or act on the content merely because it appears in the image.

## 6. Long text and multi-page handling

A single tall image can be downsampled by a receiving model, making small text unreadable. Do not solve this by shrinking the font without limit.

Proposed future behavior:

- One page when the entire text fits at the minimum tested readable font size.
- Otherwise, an optional page set with a repeated, unchanged M001 region and a different numbered text segment on each page.
- Every page carries the same non-secret group identifier, page index/count, and VDH1 manifest.
- The complete text is never silently truncated. If page generation is unavailable, omit the AI projection and retain the canonical M001 image.
- Any missing or duplicated page is reported as an incomplete AI text view. M001 software recovery remains possible from any page containing the complete binary region.

This is only a presentation proposal; no page-size or font threshold has been measured.

## 7. Separate future candidate: byte-exact AI transcription

If later research requires an AI model to reproduce arbitrary bytes, that is a different task from semantic text reading.

A possible research candidate is a chunked ASCII transcript with:
- explicit payload encoding and version;
- chunk index and total count;
- bounded chunk length;
- a per-chunk checksum;
- a final whole-payload digest;
- a local verifier that rejects any missing, duplicate, reordered, or corrupted chunk.

HEX, Base32, Base64, and confusable-character-reduced alphabets must be compared empirically. M011's current size comparison is not an OCR accuracy result. No encoding is selected by this document.

Even with checksums, AI transcription is not a reliable recovery channel until the complete transcript passes local verification. Checksums detect errors; they do not make the model's output trustworthy or authenticate the sender.

## 8. Reproducible experiment plan

### Stage R015-A — local hybrid-layout correctness

No external AI is needed for this gate.

Test:
- empty payload, short UTF-8, Chinese/English/Japanese text, punctuation, code, emoji, BOM, CRLF/LF, invalid UTF-8, and arbitrary binary;
- payload sizes 0, small, near current M001 capacity, and over capacity;
- VDH1 manifest missing/duplicate/malformed, invalid rectangles, huge dimensions, truncated PNG, wrong crop digest, wrong panel digest, unknown version, and corrupted page metadata;
- exact grayscale pixel equality between the original M001 region and the copied region;
- exact M001 byte recovery from a VDH1 crop using the unchanged decoder;
- standard M001 files continue to decode unchanged.

Acceptance: every supported case either recovers exactly or fails explicitly; no silent crop guess, no partial payload, no truncation, no M001 behavior change. Preserve negative cases.

### Stage R015-B — direct vision transcription

Compare at least:
1. plain text-only image;
2. structured text-only image;
3. M001-only image;
4. VDH1 hybrid image.

Use held-out payloads in Simplified Chinese, English, and Japanese. Include natural prose, punctuation-heavy text, code, random strings, long text, Unicode edge cases, and visually similar characters. Test both short and long images. Keep the actual submitted image files and prompts fixed.

For every trial record:
- provider, exact model/version, API or product surface, date, image dimensions and file hash;
- whether OCR, browser, code execution, or another tool was available or used;
- exact raw model response, refusal/error, latency, and any retry;
- exact Unicode match, character error rate, omissions, insertions, substitutions, line-order errors, and semantic task score separately.

Do not normalize the model response before exact-match scoring. If a normalized score is also useful, report it as a separate metric.

Use independent payloads and sessions. Report confidence intervals per language and content stratum; do not pool easy prose with random strings. As a reference planning rule, zero failures in 299 independent trials is needed for a one-sided 95% exact lower confidence bound of at least 99% in one stratum. This is not a product target or a claim that 299 trials cover all models.

### Stage R015-C — tool-assisted path

Only after R015-A/B, compare:
- direct multimodal reading with no tools;
- an AI that can invoke a trusted VDCode decoder;
- a human opening the same PNG in VDCode.

The decoder-assisted result must be scored by exact bytes, not by the AI's summary. Keep the local decoder authoritative and require explicit user permission before any external service receives a file.

## 9. Verified / proposed / unknown

| Status | Finding |
|---|---|
| Verified in repository | Existing M001 generation and exact local decode path; M011 string codec round trips; a 736-byte M001 crop was locally decoded from one prototype hybrid image |
| Literature-supported | Multimodal OCR performance varies by task; layout, fine-grained recognition, uncommon text and parsing remain difficult in published OCRBench v2 results |
| Proposed here | VDH1 outer presentation wrapper, explicit M001 crop manifest, visible UTF-8 projection, page sets, fail-closed reader behavior |
| Not yet tested | Pixel-exact region preservation across all renderers; VDH1 reader; external AI transcription; model/version generalization; long-image readability; any byte-exact AI transcript |

## 10. Scope guard

- This is design research only.
- No changes to M001 rev-0, its matrix, H0 header, RS profile, SHA-256 behavior, 3313-byte limit, or current default.
- No changes to the 0.1 Create/Read release gate.
- No camera, printing, scanning, physical-channel, lossy-transcoding, or WeChat-specific implementation.
- No AI API, runtime dependency, network feature, automatic upload, or product UI change.
- No merge or release authorization.

The 0.1 product must first prove: Create a canonical PNG → transfer it as an original digital file/attachment → import it in VDCode → recover the exact original bytes.
