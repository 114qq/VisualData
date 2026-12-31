# VisualData protocol overview

**Status:** research draft. No public, normative wire standard has been frozen.

## Current implemented baseline: M001 revision 0

The current binary spatial matrix implementation has a source-derived compatibility draft: [M001 revision 0 compatibility specification](M001-REV0-COMPATIBILITY-SPEC-v0.1.md).

Its concrete byte path is:

~~~text
raw payload bytes
  -> SHA-256 digest + zero padding
  -> RS(255,223)
  -> interleaving
  -> ECC profile permutation
  -> one-bit binary spatial matrix
  -> raster / PNG representation
~~~

The current M001 baseline is single-card, unencrypted and uncompressed. Its SHA-256 field detects accidental changes; it does not authenticate a sender. The specification is still DRAFT pending independent full interoperability review and owner approval.

## Future composable layers (not part of M001 rev 0)

Future application versions may add independently versioned layers for typed containers, compression, authenticated encryption, multi-card framing, block identifiers, file metadata or transport. These are not implicit features of M001 and must not change M001 rev 0 silently.

A future protected pipeline may be designed as:

~~~text
payload -> optional protection envelope -> M001 carrier -> file/channel transport
~~~

Decoding reverses the layers. A protected layer must authenticate successfully before any plaintext is released.

## Abstract system goal

For source bytes S, encoder E, channel T and decoder D, the goal is D(T(E(S))) = S or explicit failure. T may include file transfer, screenshot, printing, illumination, photography, copying or compression. Each channel must be tested separately; success in one channel does not imply success in another.

## Cross-cutting requirements

- Exact byte recovery or explicit failure; never guess missing bytes.
- Bounded image, memory, decompression and cryptographic resources.
- Language-neutral algorithms and deterministic test vectors.
- Independent implementations must interoperate before a format is called frozen.
- Treat decoded prompts and files as untrusted data; never auto-execute them.
- Compare against standard QR and tiled QR under matched area, payload and channel conditions.
