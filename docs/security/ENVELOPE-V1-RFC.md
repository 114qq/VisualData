# Envelope v1 · review proposal for #70

Status **proposed**. No format allocation, crypto implementation, dependencies, defaults or UI changes. Product reference [68c71a1](https://github.com/114qq/VisualData/blob/68c71a1aa49a3321f78990c839dc33fc1000ba8f/godot/VDCodePrompt/scripts/desktop_card_profile.gd). Use its 3313-byte M001 rev-0 ceiling. The envelope would be a byte string *inside* the existing carrier. Smaller grids must use the actual current limit C. Carrier recovery, payload protection and presentation are independent choices.

## Decision table

| User choice | Representation | Decision | Exposure and cost at C = 3313 |
| --- | --- | --- | --- |
| Plain | Original bytes, no discriminator or transformation | Keep current default | All content visible, no overhead, 3313 bytes |
| Damage detection / Integrity check | Mode 1, profile 0 | Defer unless a separately transportable checksum is needed | Clear bytes and length, 44 bytes overhead, 3269 bytes |
| Encrypted | Mode 2, profile 1 | First candidate for review, Argon2id v1.3 plus XChaCha20-Poly1305-IETF | Public policy and size, 78 + N bytes overhead, 3235 − N bytes |
| Encrypted | Mode 2, profile 2 | Reserved study only, Argon2id plus AES-256-GCM | If approved with 12-byte nonce, 66 + N overhead, 3247 − N bytes |

Only plain ships. No platform has passed protected-mode acceptance. The [platform matrix](CRYPTO-PLATFORM-MATRIX.md) describes blockers. No algorithm menus, automatic fallback or alternate parameters for a profile. New profiles require owner approval, independent security review, resource budgets and cross-runtime vectors. All numbers below are proposals.

## Proposed wire contract

All widths in octets. Unsigned integers use big endian, offsets start at 0. No padding, compression, native structs or trailing bytes.

| Offset | Width | Meaning |
| ---: | ---: | --- |
| 0 | 4 | ASCII VDE! = 56 44 45 21 in hex |
| 4 | 1 | Envelope version 1 |
| 5 | 1 | Mode 1 or 2 |
| 6 | 1 | Exact profile ID from the table |
| 7 | 1 | Reserved flags, must be zero |
| 8 | 2 | Exact total including trailer |
| 10 | 2 | Header length H from offset zero, includes all extensions below |

Mode 1 requires H=12. Body is the original file (possibly empty), followed by the full 32 bytes of SHA-256 over header and body. This unkeyed digest provides no sender authentication, confidentiality or repair. No name field.

Mode 2 requires H=60 for profile 1. The reserved profile 2 would use H=48. Public fields follow the common prefix.

| Offset | Width | Fixed semantics |
| ---: | ---: | --- |
| 12 | 4 | Argon2 memory in KiB, exactly 65536 |
| 16 | 2 | Passes, exactly 3 |
| 18 | 1 | Lanes, exactly 1 |
| 19 | 1 | Argon2 version 0x13 |
| 20 | 16 | Fresh CSPRNG salt |
| 36 | 24 or 12 | Fresh CSPRNG nonce, width fixed by profile |

These singleton allowlists are both lower and upper bounds. Argon2id outputs a 32-byte key, no optional secret or additional input. This is a proposed interoperability tuple to measure, distinct from a named preset in [RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html). The [memory-constrained RFC 9106 option](https://www.rfc-editor.org/rfc/rfc9106.html#section-4) uses four lanes. The single lane proposed here is unapproved. Verify the selected library's actual lanes and units against independent fixtures before approval. Never auto-tune on decode. No key caching. Each creation including retries uses new independent salt and nonce, with no pair reuse. Abort if the OS entropy source is unavailable. Profile 2 remains disabled pending a separate GCM nonce and key lifecycle review under [SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final).

The encoded bytes [0,H) in their exact received form constitute AEAD associated data, including lengths, mode, profile, parameters, salt and nonce. Ciphertext occupies [H,total−16), then a 16-byte tag. The entire encrypted inner message is a two-byte name length N, exactly N optional filename bytes and the untouched payload. N=0 omits the name. Otherwise N is 1–255 UTF-8 bytes including extension, a single NFC basename with no paths, NULs, controls, dot segments or platform-reserved names. Invalid metadata rejects the container after authentication. Never silently choose a destination, overwrite an existing file, launch content or treat a name as trusted. The filename is opt-in, hidden inside ciphertext. Combined length still leaks.

## Recognition and failure

1. Treat every legacy byte sequence as representable. A magic prefix alone cannot identify intent for arbitrary binary data. A matching prefix in auto inspection is a protected-container candidate. An explicitly expected protected mode must reject missing magic, mismatched mode or profile, including any rewritten plaintext header. Never retry another profile or expose raw content on failure. Ordinary raw access to a colliding historical file is a **separate explicit legacy import** when no protected expectation exists, with a warning and no claim of verification. Do not offer a raw retry in a protected error flow. An older reader can still recover the opaque carrier bytes.
2. Reject unsupported versions, flags, pairs and noncanonical lengths before allocation. Bound total by C and actual buffer length, check equality, exact H and minimum overhead first. Use checked subtraction for trailer and body lengths. Profile 2 and unknown extensions fail closed. Reject non-allowlisted KDF tuples before prompting or deriving anything. No allocation from attacker-selected sizes. Only one bounded worker per session, require explicit unlock, enforce process budgets and release all work on cancellation.
3. For encrypted mode require the canonical passphrase below, confirm on creation, then perform one explicit unlock attempt. Do not change payload bytes.
4. Use a reviewed one-shot authenticated open or quarantine all intermediate output privately until full tag acceptance. Only then validate inner lengths and metadata. Release verified bytes atomically or none. Clear prior preview, save/copy actions, temporary plaintext and late callbacks on any error or cancellation. A generic authentication failure covers wrong password, damage and failed tag. Unsupported format and unavailable resources may be reported separately without exposing secrets. Never persist passwords, keys or unauthenticated content.

## Product boundary under review

The current M001 carrier already checks a digest and may correct supported damage. An independent unkeyed checksum could accompany opaque bytes if the envelope later travels outside this carrier. Inside M001 alone the extra 44 bytes buy no sender identity or additional correction. Defer Mode 1 in the product until a consumer needs that separate check. If approved, show **Damage detection / Integrity check** with “Detects accidental changes. Anyone can replace the data and checksum.” Never advertise tamper resistance. Mode 1 is independent of a carrier with no payload error correction. Neither a carrier change nor a status-only reader follows from this proposal.

Use the same capacity calculation in Create, source import and the remaining-byte display. Take C from the selected carrier, count the approved mode's entire overhead including the normalized basename's UTF-8 length, and compare the original payload byte count against C minus overhead. Reject an unavailable mode or negative remaining space without truncation. Re-evaluate after any mode, carrier, file, name or text change. An empty file is valid when the overhead fits. Never use normalized text length for an arbitrary file.

In the [current Create worker](https://github.com/114qq/VisualData/blob/fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e/godot/VDCodePrompt/scripts/desktop_create_job.gd), source.bin holds the carrier input. A future protected Create must wrap before that boundary. Only the sealed envelope may reach the codec. Verify the PNG by reading it back against the exact envelope bytes. [Read](https://github.com/114qq/VisualData/blob/fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e/godot/VDCodePrompt/scripts/desktop_decode_job.gd) must treat decoded.bin as carrier output only. Validate in a separate service before [the UI](https://github.com/114qq/VisualData/blob/fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e/godot/VDCodePrompt/scripts/main.gd) enables content. Neither the UI job runner nor the file-based Python bridge should implement cryptographic primitives.

| Read state | Entry and next step | Allowed output |
| --- | --- | --- |
| Carrier recovered | Exact carrier bytes. Explicit Plain or ordinary legacy import may proceed to ready under recognition rules. Otherwise parse in private. | Carrier status only |
| Envelope valid | Canonical framing and bounds accepted. Verify Mode 1 or request explicit Mode 2 unlock. | Public format fields only, marked unverified |
| Integrity checked | Mode 1 checksum matched. Apply presentation policy. | Accidental damage status only |
| Authenticated | Mode 2 tag verified. Check private metadata and inner lengths before advancing. | No preview, save, digest or copy yet |
| Plaintext ready | Current generation, selected policy permits content, all applicable checks passed. | Preview and explicit save or copy in Share, subject to file and clipboard policy |

A status-only reader must stop at the applicable verified status without publishing payload, filename, digest, thumbnail, comparison result or export actions. No current release of that mode is implied. All transitions bind to one generation. A new import, cancellation, policy switch, failed check or close revokes access immediately. A late worker cannot restore it. Failure to publish a verified file is a separate state. Retain only the authorized in-memory result for an explicit retry while the same session remains ready. Do not claim success for a missing receipt.

## Proposed passphrase input contract

Count strictly encoded UTF-8 octets, never display glyphs or UTF-16 units. Reject ill-formed input, U+0000 and code points unassigned in Unicode 15.1.0. Reject empty input and raw encodings over 4096 bytes **before** normalization, limiting reads and allocations during conversion. Apply [NFC](https://www.unicode.org/reports/tr15/) and require 1–1024 UTF-8 bytes after normalization. These two bounds are proposed application limits. Do not add a BOM, trim, fold case or normalize line endings. Compare both creation entries after canonicalization. A separate creation-strength policy is still required. These rules never apply to the payload.

Pin one reviewed normalizer plus the [Unicode 15.1.0 data files](https://www.unicode.org/Public/15.1.0/ucd/) across the native desktop, Android, iOS and browser WASM builds. Require identical data digests, the versioned NormalizationTest.txt and byte vectors on every target. Do not inherit the host locale, platform text widget or browser's current Unicode version. Missing or incompatible tables disable the profile. A later Unicode revision requires a new reviewed profile, keeping old tables available for existing cards.

## Capacity worksheet

For integrity, 12 + 32 = 44. For encryption, 12 + 8 + 16 + nonce + 2 + N + 16. Subtract the chosen overhead from C. A negative result means the envelope does not fit even when empty. Count UTF-8 name bytes, not characters.

| N | Profile 1 maximum | Reserved profile 2 maximum |
| ---: | ---: | ---: |
| 0 | 3235 | 3247 |
| 8 | 3227 | 3239 |
| 255 | 2980 | 2992 |

See [threat model](THREAT-MODEL.md), [test plan](ENVELOPE-TEST-PLAN.md) and [executed arithmetic](evidence/capacity.txt).
