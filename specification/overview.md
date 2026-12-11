# VisualData protocol overview

Status: draft, pre-v0.1; no stable wire format yet.

## Requirements
Self-contained payload, offline decoding, exact byte recovery, explicit versioning, bounded resource usage and reproducible interoperability tests. Physical channels include print, photo, screenshot and copy.

## Pipeline
Payload → typed container → lossless compression → optional authenticated encryption → error correction → visual mapping. Decode in reverse; reject invalid or incomplete data rather than guessing.

## Container design
Specify magic, version, flags, codec identifiers, lengths, block indices, integrity fields and byte order. Define canonical serialization and limits before freezing format. Public metadata must not contain secrets. Use SHA-256 for unencrypted integrity checks (not authenticity); optional AEAD with unique nonce and password KDF such as Argon2id, authenticated headers and explicit parameters. Never publish keys or passwords.

## Visual baseline
Use tiled standard QR symbols with quiet zones, block IDs, payload identifier and reassembly checks. Later compare custom monochrome and color layouts under identical physical conditions. Keep error correction outside encryption.

## Safety and compatibility
Bound image size, decompression output and KDF costs. Treat decoded prompts as untrusted data, never automatically execute. AI integration requires compatible tools unless direct recognition is empirically demonstrated. Publish test vectors and retain old decoders.
