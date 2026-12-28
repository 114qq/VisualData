# R017 — Natural environment as a non-manufactured information carrier

**Status:** exploratory research only  
**Issue:** [#88](https://github.com/114qq/VisualData/issues/88)  
**Priority:** future research; does not delay VisualData 0.1.

## 1. The idea

Explore information exchange without a purpose-built digital image, printed card, USB device, or social/chat attachment. The surrounding natural environment—fallen leaves, loose stones, branches, terrain, shadows, water, clouds and other observable phenomena—may become the carrier or channel.

The important distinction is not “information with no medium.” Information always needs a physical state and an observable channel. The target is **information without a conventional manufactured carrier or online platform**: the environment itself holds or expresses the signal, and the receiver observes it directly or visits the shared place.

## 2. Four different roles for nature

| Role | Example | Can the sender write arbitrary information? | Initial assessment |
|---|---|---:|---|
| Writable natural arrangement | Arrange fallen leaves, loose stones or twigs into a pattern | Partly, by moving/choosing objects | Most practical low-bandwidth prototype |
| Read-only natural feature | Leaf veins, stone grain, tree rings, rock strata | Usually no | Better as identity, reference, fingerprint or mnemonic |
| Place/route carrier | Sequence of terrain features, landmarks and directions | Partly, by choosing a route | Useful for short instructions; low capacity and location-bound |
| Transient ambient channel | Clouds, shadows, wind, waves, ripples | Generally no direct control | Possible event cue or low-bit signal; unreliable for arbitrary data |

These roles must not be mixed. A naturally occurring pattern is not automatically a writable storage medium.

## 3. Most feasible first experiment: a reversible field alphabet

Start with loose, already-fallen leaves and loose stones. Do not damage living plants or sensitive habitats.

Define a tiny symbol language using robust observable properties:
- number of objects in a group;
- orientation (e.g. aligned / rotated);
- grouping and spacing;
- position within a small agreed grid;
- sequence direction and start/end markers.

Avoid subtle color differences, because lighting, aging and species variation make them fragile.

A sender arranges the objects temporarily in a safe place. A receiver observes the same arrangement directly, without needing to receive a photo or open a social app. The message can be a short instruction, rendezvous cue, route hint or index. It is not initially intended to carry arbitrary files.

Add framing only after the basic alphabet is readable: start/end, sequence number, duplicate/repeat marker and a small checksum or parity convention. Measure net recoverable symbols, not just the number of visible objects.

## 4. What about clouds?

Clouds are compelling because they are not manufactured objects and may be visible to many observers. But they are not under the sender's control. Shape, movement, timing and visibility depend on weather and geography.

A plausible experiment is only a **shared observation protocol**:
- sender and receiver agree on a place or region and a time window;
- classify a small number of broad states or events;
- test whether independent observers agree;
- measure availability, false positives, time synchronization and geographic coverage.

Clouds may be useful as a synchronization cue or very-low-bandwidth ambient signal. They should not be described as a dependable medium for writing arbitrary messages or exact bytes. If the phenomenon cannot be selected or controlled, it is a channel/source, not a writable store.

## 5. Other natural candidates

- **Landmarks and terrain:** encode a sequence of turns, features or viewpoints. Requires shared geography and physical access; changes over time.
- **Shadows:** can provide time-dependent symbols if an object arrangement and observation window are agreed. Weather and season affect reliability.
- **Water and waves:** transient, noisy, and difficult to control; likely useful only for coarse event cues.
- **Tree rings, sediment, rock strata and mineral growth:** natural records of history, not interactive communication media. Treat as archival analogies, not writable message channels.
- **Natural textures:** possible source of unique identifiers or entropy, but not a way to encode new payload unless a sender can choose or alter the observed state.

## 6. Experiment plan

### R017-A — leaf/stone symbol language
1. Define 2–4 symbol states using count, orientation, grouping and position.
2. Create 8–32-symbol test messages.
3. Ask multiple independent observers to decode without hints.
4. Test different viewing distances, light levels, backgrounds and object variations.
5. Measure inter-reader agreement, symbol error rate, exact-message recovery, reading time, setup time, symbols per square metre and disturbance after 1 hour / 1 day / weather exposure.
6. Add a simple repeat/parity scheme and measure whether it improves recovery enough to justify extra space.

### R017-B — landmark/route protocol
Test short route/landmark sequences. Measure ambiguity, location dependence, accessibility, landscape change and number of independent choices that observers can reliably distinguish.

### R017-C — clouds and transient events
Use only broad, agreed classifications during fixed observation windows. Measure inter-observer agreement, availability, false positives, time synchronization and coverage. Stop if it is less reliable than a simple shared convention.

### R017-D — natural-channel robustness
Test occlusion, rearrangement, weather, lighting, seasonal change, animal/human interference and observer variation. Compare human reading, direct sensor classification and optional AI interpretation as separate reader types.

## 7. Evaluation criteria

Every candidate reports:
- net payload symbols/bits per area or observation window;
- exact-message recovery rate and inter-reader agreement;
- setup and decode time;
- persistence and disturbance probability;
- required shared location, time, codebook and context;
- whether it supports arbitrary data, short instructions or only semantic cues;
- whether it is writable, read-only or stochastic;
- environmental impact, reversibility and failure modes.

The key metric is **reliably recoverable information under real conditions**, not theoretical symbol density.

## 8. Safety and scope

- Research only. No M001 rev-0, codec, UI or 0.1 product changes.
- Do not delay the original Create → original PNG file transfer → Read → byte-exact recovery release.
- Use only loose, already-fallen, non-living material and reversible arrangements.
- Do not cut, carve, break, strip bark, remove living material, disturb wildlife, alter waterways or leave litter.
- Do not trespass or place signals on roads, railways, utilities, protected areas or culturally sensitive sites.
- Do not claim privacy, security, durability or exact byte recovery without evidence.
- AI may assist interpretation, but is not authoritative for exact recovery.

## 9. Relationship to existing research

- [R004 — Physical channel model (#5)](https://github.com/114qq/VisualData/issues/5): print/screenshot distortion baseline; R017 extends the channel to natural surroundings.
- [R016 — Equal-area planar and 3D volume density (#85)](https://github.com/114qq/VisualData/issues/85): compares density by physical area/volume; R017 asks whether the environment itself can be the carrier without a conventional artifact.
- [R012 — Visual symbol methods (#10)](https://github.com/114qq/VisualData/issues/10): useful for comparing robust symbol states.
- [R002/R003 — Tiled QR (#4)](https://github.com/114qq/VisualData/issues/4): framing/reassembly concepts may transfer, but R017 does not assume a QR-like printed carrier.
- [R015 — AI-readable visual presentation (#83)](https://github.com/114qq/VisualData/issues/83): AI can be an optional reader, not the authority for exact bytes.

## 10. Decision gate

Deliver a taxonomy, a reversible leaf/stone proof-of-concept, a feasibility comparison against landmarks and clouds, and a reproducible test log. Recommend one of:
- viable low-bandwidth natural communication use case;
- further experiment with explicit limitations;
- no-go for reliable information transmission.

**Current hypothesis:** reversible arrangements of loose natural objects are the best practical starting point. Clouds are interesting as ambient signals but are unlikely to be controllable, persistent or precise enough for arbitrary data.
