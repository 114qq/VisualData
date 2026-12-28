# Envelope acceptance plan · #70

All cryptographic vectors are **planned, unexecuted**. Approval of a profile, implementation and independent review must precede computation. [Capacity arithmetic](evidence/capacity.txt) is separate.

## Mode 1 · unkeyed damage detection

Planned vectors, no digests generated here. Header bytes are the fixed eight octets `56 44 45 21 01 01 00 00`, the two-byte total below and `00 0c`. The positive fixture trailer is the full 32-byte SHA-256 of the exact header followed by the payload. Freeze independent expected trailer bytes in a reviewed vector set before implementation tests. Never compute the expected values with the component under test.

| Fixture | Total bytes in hex | Payload | Expected |
| --- | --- | --- | --- |
| D0 | 00 2c | empty | accept, zero-byte output |
| D1 | 00 33 | 00 ff 80 0d 0a 41 00 | accept all seven octets |
| D2 | 0c f1 | byte j modulo 256 for j = 0..3268 | accept exactly 3269 payload bytes |

- Refuse 3270 payload bytes, a truncated trailer, mismatched total, nonzero flags and unknown mode/profile. No preview or output. No KDF for any Mode 1 case.
- Change one checksum octet or the first octet of D1 with the original trailer. Require a damage error and no output.
- For the changed D1 payload with a newly computed public checksum, require acceptance of the **changed** bytes. Show accidental damage detection only. Never label the sender verified or the file authenticated. Under an explicitly encrypted expectation, refuse the same input at policy dispatch.

## UI and lifecycle acceptance

1. Begin with a valid result. Replace it with legacy bytes starting with VDE! and invalid framing. Auto inspection must not publish them. A fresh, explicit legacy import outside protected expectations must show a warning and recover every original octet including the prefix. A genuinely empty legacy file remains valid in Plain. Check both again with an expected protected mode and require rejection.
2. Try wrong password, modified header, changed ciphertext, tag failure and malformed private metadata. No “open as plain” shortcut, retry in a weaker mode, plaintext, private filename, stale Save, compare or clipboard actions. Check every intermediate state against the [permission table](ENVELOPE-V1-RFC.md). A status-only presentation must never reach content actions.
3. Pause unlock before its reply. Cancel, replace the card, switch modes and close in separate trials. Release the old worker. Assert no publication, no live workers or temporary plaintext and no resurrection of a previous result. Block a second unlock while the first owns resources.
4. Fail a save after authenticated readiness. Confirm the destination is checked before a retry, the input remains intact and only an explicit retry in the original generation can save. Inspect all bridge inputs, logs and temporary locations for synthetic secret markers. Explicitly test denied cleanup and interrupted publication.
5. Compare preflight and import at each exact capacity and one byte beyond. Change the optional basename across a UTF-8 length boundary without changing payload data. No stale count or truncation.

## Passphrase conformance

Use the shared Unicode 15.1.0 conformance corpus and publish build and data hashes. Exercise raw UTF-8 lengths 4095, 4096 and 4097 with a spy on the normalizer. Above 4096 must never reach it. Raw acceptance does not imply final acceptance. Independently check NFC lengths 0, 1, 1024 and 1025 bytes. Test 512 repetitions of U+0045 U+0301 (1536 input bytes, 1024 normalized bytes) and one extra ASCII character. Reject U+0000, malformed sequences, isolated surrogates and code points unassigned in 15.1.0. Check composed versus decomposed confirmation, distinct trailing space and case, missing tables and a runtime with a different host Unicode version. Never normalize the file body.

## Mode 2 · fixed test-only inputs

Use synthetic UTF-8 password `Test-Only-É-07`, its canonically equivalent decomposed E + U+0301 spelling, and negative `Test-Only-É-08`. A component test may use the 32 octets 00 through 1f as a test key. The integrated password tests must derive their own test key. Salt 00 through 0f. For fixture index i (0–6), use 23 zero octets followed by i for profile 1. Never expose a deterministic entropy option in production. Generate the reference vectors once in an isolated test harness and reuse recorded bytes for decryption tests. Never supply real credentials.

| i | Payload and name | Expected after a successful open |
| --- | --- | --- |
| 0 | empty, unnamed | real zero-byte output |
| 1 | 41 | one byte |
| 2 | 00 ff 80 0d 0a 41 00 | all seven bytes including both NULs |
| 3 | ef bb bf 41 0d 0a 42 0a | BOM and both line endings unchanged |
| 4 | byte j modulo 256 for j=0..3234 | exactly 3313 envelope bytes |
| 5 | same pattern for 3227 bytes, name file.bin | exactly 3313 envelope bytes |
| 6 | one byte 00, name 文.bin | name length 7 UTF-8 bytes |

Record per fixture the profile revision, library build, canonical password bytes, salt, nonce, header/AAD, inner bytes, ciphertext, tag, serialized bytes, expected result and source digest. No expected ciphertext is claimed here. Require independent known-answer review and bitwise agreement for fixed vectors. For live encryptions check two creations differ in both random fields and both open correctly. Check the entropy-error path. No statistical safety claim from a few samples.

## Reject without publication

- Under a protected expectation reject empty input and historical raw magic collisions. No auto-downgrade. Reject unknown mode, profile, version, flags, malformed lengths, trailing bytes and truncation at each byte including all field boundaries.
- Exercise wrong password, single-bit changes to each public field, ciphertext and tag. Verify no unauthenticated output, previews, stale Save or clipboard actions. Use a test spy to prove unsupported or excessive KDF parameters, zero, max integers, overflow attempts and missing bytes never start derivation. Check one byte over every capacity, malformed UTF-8, a path-like name and a name exceeding the inner body.
- Exercise cancellation during verification, close, retry, stale response, memory denial and interrupted publish. Inspect logs for accidental fixture secret retention. Leave failed runs in the manifest.
- For each approved profile require Windows, Linux and browser producers against every consumer, including self. Compare exact file bytes and lengths. Confirm old readers retain opaque carrier bytes. Repeat on physical Android and iOS before claiming either. Gate WeChat separately. Record CPU, peak resident memory, wall time and package deltas separately from correctness. No benchmark result is supplied.
