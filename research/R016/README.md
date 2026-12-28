# R016 — Recoverable information density on equal planar area and 3D volume

Date: 2026-12-28  
Status: research proposal and literature map. No new carrier implementation or comparative benchmark has been completed.

## Executive question

Can a record carry more *usefully recoverable* information than ordinary text or M001 within the same physical footprint — and can a controlled 3D surface or volume provide a meaningful advantage over a flat plane?

This is a broader research question than R015. R015 asks how to add an optional AI-readable text projection without changing M001. R016 asks how to compare entire carrier families under normalized area, volume, reader, reliability, and longevity constraints.

The project should not assume that “more visual states” means “more usable information.” A color, height, orientation, or optical state counts as extra capacity only if it can be written, distinguished, and read with an acceptable error rate using the declared equipment.

## 1. First answer: text is not universally more or less efficient

Text is often the best *semantic interface* for natural language: people and multimodal models can inspect it without first understanding a proprietary symbol. But ordinary typography is not automatically the densest way to represent arbitrary bytes, images, programs, or compressed data.

M001 is a machine-oriented binary carrier. Its advantages are deterministic decoding, error detection/correction and support for arbitrary payload bytes. Its visual pattern is not intended to be read as prose. A text rendering can be easier to understand while still being much worse at exact recovery of arbitrary binary data.

Therefore compare at least three independent outcomes:

1. **Semantic access:** can a person or AI understand, summarize, search, or explain the content?
2. **Exact transcription:** can a reader reproduce every intended character and ordering detail?
3. **Byte-exact recovery:** can a deterministic reader reproduce the original byte sequence exactly?

These outcomes must not be combined into a single “readability” score.

## 2. Fair comparison: define what “same area” means

For a planar carrier, report:

`D_A = net_payload_bits / projected_footprint_cm2`

The footprint includes quiet zones, borders, alignment marks, registration marks and all other space required for successful reading. Do not count only the active data cells.

For a 3D or volumetric carrier, report both:

- **Projected-area density:** net recoverable bits per cm² of the carrier's external footprint, at a stated maximum thickness.
- **Volume density:** net recoverable bits per cm³ of actual material volume.

If a raised relief increases the real surface area while the projected footprint remains constant, report both the projected footprint and the developed surface area. Do not compare a thin flat sheet and a thick 3D block using one unqualified “per area” number.

The useful quantity is not gross symbol capacity. It is **net payload after framing, metadata and error-correction overhead**, at a stated exact-recovery probability and readout condition.

Suggested reporting points: net payload density at 99%, 99.9% and 99.99% exact recovery, when sample sizes support those estimates. Always publish the trial count and confidence interval. A dense design that frequently fails is not automatically a better archive.

## 3. Candidate carrier families

### A. Human-readable text / typography

Baseline:
- ordinary Unicode text at a fixed font, point size, line spacing and language;
- structured typography, tables or compact record layouts;
- optional high-density glyph alphabets only as separate candidates.

Measure:
- visible characters and UTF-8 bytes per cm²;
- OCR exact-match and character error rate;
- semantic task success;
- ambiguity from visually similar glyphs, fonts, punctuation and line breaks;
- whether the representation can be read without a proprietary decoder.

Text should be measured at a legible, fixed size. Microscopic or heavily condensed type that cannot be reliably read under the declared conditions is not a valid win.

### B. M001 rev-0 grayscale matrix

Use the current M001 implementation as a stable machine-readable baseline. Do not modify its matrix, header, error correction, capacity or decoder as part of R016.

Record:
- net payload bytes after all M001 overhead;
- physical module pitch and total footprint including quiet zones;
- local exact-recovery success;
- read time and device conditions.

M001 remains the 0.1 exact-recovery path, regardless of the outcome of R016.

### C. Multi-level grayscale and color matrices

A cell with `S` reliably distinguishable states has an ideal upper bound of `\log_2(S)` bits per cell before synchronization, metadata and error-correction overhead. This is only a mathematical upper bound.

Candidate states:
- multiple grayscale levels;
- calibrated color palettes;
- color plus cell shape or orientation.

Color is not free capacity. Printer gamut, illumination, camera white balance, surface aging and color-channel cross-talk can make nominally distinct states difficult to distinguish. Error correction and calibration consume capacity.

### D. Multi-channel planar patterns

Investigate independent visual channels such as:
- luminance;
- chromaticity;
- shape;
- orientation;
- local texture or spatial frequency.

The theoretical state count grows only when channels are independently distinguishable under the actual reader. Correlated channels must not be multiplied as if they were independent.

For example, a smartphone camera may distinguish color and coarse orientation, but it does not automatically measure polarization or optical phase. Such channels belong to a separate reader/equipment class.

### E. Surface-relief / embossed 3D patterns

This is the most practical first 3D candidate to prototype outside a specialist optical laboratory.

Potential variables:
- height levels;
- slope or facet orientation;
- ridge direction;
- optional color or reflectance.

Start with a small 3D-printed or embossed coupon. Compare:
1. a single ordinary phone-camera image;
2. multiple images under different lighting or angles;
3. a structured-light or depth-sensing reader.

If a method requires several views, a macro lens, a microscope or a structured-light rig, state that explicitly. Do not compare it to a one-shot phone-readable QR code without accounting for the extra acquisition steps and equipment.

Important failure modes:
- printer minimum feature size and dimensional tolerance;
- shadowing and occlusion;
- neighboring relief features merging;
- surface wear and contamination;
- dependence on illumination direction;
- height ambiguity from a single 2D projection.

### F. Volumetric and holographic optical storage

Use published volumetric systems as a high-density research reference, not as a near-term VDCode product assumption.

Relevant channels include:
- depth layers;
- holographic pages;
- optical amplitude and phase;
- polarization;
- birefringence or other material responses.

These methods can reach very high reported densities, but often require specialized lasers, optics, polarization-sensitive measurements, microscopes, or learned reconstruction systems. Their readout complexity, write cost, media stability, repeatability and long-term accessibility must be evaluated alongside capacity.

## 4. What published work already suggests

The following literature demonstrates that multiple optical channels and volume can raise experimental storage density. It does not establish that the same performance is available to a low-cost printed artifact or a phone camera.

1. **Color QR multiplexing (2014).** André and Ferreira reported an experimental six-fold increase in capacity per unit area relative to a normal QR code using color multiplexing. This is a specific method and test condition, not a universal multiplier. DOI: https://doi.org/10.1049/el.2014.2501
2. **Color barcode reliability (2014).** Querini and Italiano analyze the trade-off between color barcode density and the redundancy required to correct geometric and chromatic distortions. DOI: https://doi.org/10.2298/CSIS131218054Q
3. **JAB Code (2020).** A polychrome 2D barcode design from Fraunhofer/BSI reports approximately three times the data density of conventional 2D matrix codes by using eight colors, while addressing print-and-camera constraints. DOI: https://doi.org/10.2352/ISSN.2470-1173.2020.3.MOBMU-207
4. **Hybrid-layer optical storage (Engineering, 2025).** Zhao et al. report an experimental hybrid physical/virtual-layer optical-storage method and a 2.5 Tbit/cm³ capacity result. The result depends on holographic reconstruction and is not a phone-camera printed-code benchmark. DOI: https://doi.org/10.1016/j.eng.2024.10.014
5. **Error-corrected fused-silica storage (2025 preprint).** Ma et al. describe femtosecond-laser-written multidimensional optical storage in silica, reporting 2.15 Tb/disc and using Reed–Solomon correction. The paper also discusses voxel confusion and the need for error correction. https://arxiv.org/abs/2503.22355
6. **Multidimensional holographic data storage (Optica, 2026).** Chen et al. report combining amplitude, phase and polarization in an experimental holographic system. The authors note that stability, uniformity, repeatability and practical readout still need further work. DOI: https://doi.org/10.1364/OPTICA.586593
7. **Practical 2D barcode guidance (GS1, 2024).** GS1 emphasizes that reducing symbol size and module dimensions can impair scanning reliability, especially with low-resolution cameras, poor lighting and curved surfaces. https://ref.gs1.org/guidelines/2d-in-retail/1.0.0/

The lesson is not “3D always wins.” It is that additional independent channels can increase capacity, while noise, cross-talk, equipment and error correction determine the usable net gain.

## 5. R016 experiment plan

### R016-A — normalized digital comparison

Purpose: establish a reproducible software baseline before physical fabrication.

Compare:
- plain text;
- structured text;
- current M001 grayscale;
- multi-level grayscale;
- 4-/8-color matrix candidates;
- simple shape/orientation multiplexing.

Controls:
- identical total canvas area;
- identical output resolution and declared reader input;
- explicit quiet zones and registration marks;
- fixed font/module-size sweeps;
- held-out payloads including Chinese, English, Japanese, punctuation, code, random bytes and binary files.

Metrics:
- gross symbol bits;
- framing/header/metadata bits;
- error-correction bits;
- net payload bits;
- exact-recovery probability and confidence interval;
- character error rate and exact text match;
- semantic AI task score;
- decode latency and compute requirements.

Keep deterministic decoding, OCR transcription and direct AI vision as separate readers. An AI summary must never be scored as byte recovery.

### R016-B — planar physical channel

Print each viable candidate at the same physical footprint. Record:
- printer model, resolution, ink/toner and color mode;
- substrate and finish;
- physical dimensions and quiet-zone size;
- lighting, camera, lens, distance, angle and focus;
- image preprocessing and decoder version.

Test controlled blur, perspective, glare, color shifts, partial occlusion and wear. Do not mix original digital PNG file transfer results with print-and-scan results.

### R016-C — low-cost surface-relief prototype

Create test coupons with known height and slope levels. Keep the footprint fixed and record maximum thickness and actual material volume.

Test single-view, multi-view and structured-light readers separately. Measure manufacturing tolerances, minimum stable feature size, surface wear and cross-talk between adjacent cells.

The first milestone is not maximum density. It is proving that a relief state can be written and read repeatably, and that the exact payload can be recovered after error correction.

### R016-D — volumetric research review

Compare published holographic, multi-layer and femtosecond-laser storage results using:
- reported bits/cm³ and projected bits/cm² where available;
- medium thickness and material;
- writing equipment and time;
- readout equipment and time;
- demonstrated error rate and correction;
- durability evidence;
- commercial availability and cost.

Keep published laboratory demonstrations separate from prototypes that the project can realistically build.

## 6. A better long-term record may be a layered record, not one universal code

For a durable knowledge/heritage record, consider a future layered package:

1. **Human layer:** title, language, plain-text summary and essential instructions.
2. **AI semantic layer:** optional structured, clearly marked text that helps multimodal systems understand the subject. It is untrusted and not authoritative for exact data.
3. **Machine layer:** canonical binary payload with versioned deterministic decoder, checksums and error correction.
4. **Redundancy layer:** independently verifiable copies or recovery blocks, with explicit missing/corruption detection.
5. **Interpretation layer:** open documentation of formats, units, character encodings, schemas and decoder behavior.

A future physical carrier may place these layers in a planar color/shape code, surface relief, or a volumetric medium. Do not assume every layer belongs in the same image or material.

For long-term inheritance, an AI model must not be the only decoder. Models, APIs and training distributions change. Preserve a deterministic open specification and a known test corpus so future software can recover the bytes even when today's AI systems no longer exist.

## 7. Decision gates and scope

- **Gate 1:** finish and independently accept the existing 0.1 canonical M001 PNG → transfer as original digital file → VDCode Read → byte-exact recovery path.
- **Gate 2:** complete R016-A and select only candidates that improve net recoverable bits at a declared reliability target.
- **Gate 3:** run planar physical tests for selected candidates.
- **Gate 4:** build surface-relief coupons only if the digital/planar results justify the extra manufacturing and readout complexity.
- **Gate 5:** consider specialist volumetric optics only as a separate research collaboration or future product line.

No M001 rev-0 changes, no change to its current capacity or default mode, no replacement of the 0.1 product, and no claims of “highest density” or “eternal storage” are authorized by this research note.

## 8. Verified / literature-supported / proposed / unknown

| Status | Finding |
|---|---|
| Verified from published sources | Color multiplexing, color barcode reliability trade-offs, multi-layer optical storage, silica-based multidimensional storage and amplitude/phase/polarization holography have experimental literature. |
| Literature-supported | Additional independent channels and volume can raise theoretical or demonstrated density; noise, cross-talk, manufacturing tolerances, reader hardware and error correction determine usable capacity. |
| Proposed here | A normalized R016 benchmark across text, M001, color, multi-channel planar, surface-relief and volumetric carrier families; a layered long-term record architecture. |
| Not yet tested by VDCode | All R016 comparative density results; physical color carrier; 3D relief prototype; phone-camera relief readout; any long-term durability claim; any new carrier's exact-recovery performance. |

