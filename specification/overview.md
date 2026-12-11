# VisualData protocol overview

Status: research draft, pre-v0.1; no normative wire format yet. Language-neutral specification follows validated models and methods.

## Abstract system
For source bytes S, encoder E, physical channel T and decoder D, the goal is D(T(E(S))) = S or explicit failure. T includes printing, illumination, photography, screenshot, copying and compression. See [models](../models/README.md).

## Pipeline
Payload → typed container → lossless compression → optional authenticated encryption → error correction → visual mapping. Decode in reverse. Never guess missing bytes.

## Candidate container
Specify magic, version, flags, codec IDs, lengths, block indices, integrity fields, canonical serialization, byte order and limits. SHA-256 detects accidental corruption but does not authenticate origin. Optional AEAD requires unique nonce per key, authenticated headers and explicit parameters; password KDF such as Argon2id. Never publish keys.

## Visual methods
Compare tiled standard QR (quiet zones, block IDs, payload identifier, reassembly checks) against candidate monochrome/color layouts under identical conditions. Error correction is outside encryption. No visual method is yet selected as final.

## Normative requirements for future versions
Self-contained offline payload, exact recovery, explicit failure, bounded image/decompression/KDF resources, test vectors, backwards compatibility. Treat decoded prompts as untrusted data; no automatic execution. AI tool support must be verified. Specify algorithms and pseudocode independently of language; independent implementations must interoperate.
