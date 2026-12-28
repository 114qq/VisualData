# Envelope acceptance plan · #70

All cryptographic vectors are **planned, unexecuted**. Approval of a profile, implementation and independent review must precede computation. [Capacity arithmetic](evidence/capacity.txt) is separate.

## Fixed test-only inputs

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

- Empty carrier and historical raw magic collisions under explicit legacy policy. No auto-downgrade. Reject unknown mode, profile, version, flags, malformed lengths, trailing bytes and truncation at each byte including all field boundaries.
- Exercise wrong password, single-bit changes to each public field, ciphertext and tag. Verify no unauthenticated output, previews, stale Save or clipboard actions. Use a test spy to prove unsupported or excessive KDF parameters, zero, max integers, overflow attempts and missing bytes never start derivation. Check one byte over every capacity, malformed UTF-8, a path-like name and a name exceeding the inner body.
- Exercise cancellation during verification, close, retry, stale response, memory denial and interrupted publish. Inspect logs for accidental fixture secret retention. Leave failed runs in the manifest.
- For each approved profile require Windows, Linux and browser producers against every consumer, including self. Compare exact file bytes and lengths. Confirm old readers retain opaque carrier bytes. Repeat on physical Android and iOS before claiming either. Gate WeChat separately. Record CPU, peak resident memory, wall time and package deltas separately from correctness. No benchmark result is supplied.
