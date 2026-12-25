> **Scope status update (2026-12-22): DEFERRED.** The project owner has decided that the first Prompt MVP will encode the original prompt text bytes directly, without a VDCC JSON envelope, metadata, schema validation, or canonicalization. This document and its schema/test vectors are retained as exploratory future research only. They are not requirements for VDCode Prompt v0.1.

# VDCode Context Capsule (VDCC) — format draft 0.1

**Status:** proposed application-level data format; not frozen, not implemented, not independently validated.  
**Purpose:** portable, structured, non-executable AI prompt/workflow packages. VDCC is independent of M001. It may be carried as a file, pasted JSON, link payload, QR payload, or later VDCode visual payload.

## 1. Design goals

1. Preserve prompt/workflow structure across AI providers and applications.
2. Be human-reviewable and machine-parseable.
3. Support variables, instructions, examples, attribution and compatibility hints.
4. Fail closed on unsupported versions, malformed structure, or digest mismatch.
5. Never execute prompts, tools, scripts, or URLs during import.
6. Keep the application format independent of the visual transport and M001 wire format.

## 2. Files

- JSON Schema: `schemas/vdcc-0.1.schema.json`
- Example: `applications/examples/vdcc-example-0.1.json`

The schema validates structural shape. It does **not** calculate or verify the digest, prove authorship, detect malicious prompt instructions, or establish that a named model/tool exists.

## 3. Top-level envelope

| Field | Required | Meaning |
|---|---:|---|
| format | yes | Constant `vdcc` |
| version | yes | Exact format version `0.1` |
| id | yes | Opaque package identifier, 1–64 ASCII identifier characters |
| created_at | no | RFC 3339 date-time |
| locale | no | BCP 47-like language tag (initially advisory) |
| author | no | Display attribution; not authenticated |
| license | no | SPDX identifier or human-readable declaration; not legally verified |
| tags | no | Up to 20 discovery labels |
| content | yes | Prompt/workflow content |
| integrity | yes | SHA-256 digest metadata |

Unknown fields are rejected in 0.1. A future version may add fields; consumers must not silently reinterpret unknown versions.

## 4. Content model

- `kind`: `prompt` or `workflow`.
- `title`, optional `description`, and required non-empty `body`.
- `variables`: declared named inputs with required flag and optional default.
- `instructions`: plain-language guidance for a human recipient.
- `examples`: illustrative input/output pairs, not executable tests.
- `compatibility`: advisory model/tool names. These are hints, not proof of capability and not permission to invoke tools.

Version 0.1 intentionally excludes arbitrary binary attachments, remote imports, executable scripts, tool-call payloads, secret fields, signatures, encryption, marketplace metadata, and revocation.

## 5. Canonical serialization and digest

For deterministic hashing:
1. Construct the JSON object.
2. Serialize the `content` object alone using JSON Canonicalization Scheme (JCS), RFC 8785, UTF-8.
3. Compute SHA-256 over those canonical bytes.
4. Store lowercase hexadecimal digest in `integrity.digest`, with `algorithm=sha-256` and `scope=content-jcs`.

The digest covers only `content` in v0.1. It does not cover author, license, tags, id, or created_at. Therefore those envelope metadata fields are not protected against alteration. This limited scope is deliberate for the first draft and must be revisited before any provenance/security claim. A future revision may define a canonical signed envelope covering all security-relevant fields.

JCS does not normalize Unicode strings. Producers must preserve exact string code points; consumers must hash the parsed content according to RFC 8785 and must not silently trim, normalize, or rewrite text before verification.

JSON Schema validation and digest verification are separate required checks. A schema-valid package with a wrong digest must be rejected.

## 6. Import and safety behavior

Recommended import sequence:
1. Enforce raw input byte limit before parsing (application-configured; do not assume M001's theoretical maximum is usable).
2. Parse UTF-8 JSON; reject duplicate object keys.
3. Require supported `format` and `version`.
4. Validate against the pinned JSON Schema and enforce format/date-time semantics.
5. Canonicalize `content` using RFC 8785 and verify SHA-256.
6. Display a preview with source/author clearly marked as unverified.
7. Let the user explicitly copy/export the prompt.

Never automatically:
- execute prompt text or code;
- invoke AI tools or connectors;
- fetch URLs;
- load remote assets;
- install dependencies;
- grant permissions or expose secrets.

Treat all content, including author names, compatibility hints, examples, and visible labels, as untrusted user-supplied data. The digest only detects changes relative to the included digest; an attacker can replace both content and digest.

## 7. Size and transport boundary

The schema's character limits are defensive structural bounds, not a promise that a package fits a VDCode symbol. The complete serialized envelope includes JSON field names, metadata and digest overhead. The actual byte size must be measured after serialization.

The current M001 source declares a 3313-byte profile-3 design ceiling for its largest grid, but runtime acceptance and physical-channel reliability are not established by this document. A VDCC producer targeting M001 must measure the complete UTF-8 envelope bytes and fail clearly if it exceeds a separately verified application limit. Do not truncate content silently.

## 8. Example and test vector

The example package uses ASCII-only content so the JCS serialization is easy to inspect. Its digest is SHA-256 of the canonical `content` object only:

`b8887f192bc0382beaacaf4d9e090b0250d538e5fab6b4716fa148deceb24e63`

The example is a documentation test vector, not proof that a validator implementation has been run. Implementations should add independent RFC 8785 test vectors, duplicate-key rejection tests, wrong-digest tests, unsupported-version tests, and size-boundary tests.

## 9. Versioning and compatibility

- Version is explicit and exact.
- Consumers must reject unknown major or minor versions rather than guessing.
- 0.1 has no extension mechanism; unknown fields fail validation.
- The application schema can evolve independently from M001. A future transport adapter maps serialized VDCC bytes to an existing visual encoder without changing M001.
- A format change requires a new schema, examples, test vectors, migration note and compatibility review.

## 10. Open decisions before implementation

1. Should the digest cover the full envelope excluding integrity, rather than only content?
2. Should a future signed format use COSE or another standard container?
3. Should workflow steps be structured objects in 0.2, or remain plain text?
4. Should licensing be an SPDX enum or remain a free-form declaration?
5. What exact raw byte and nesting limits should the application enforce?
6. Is a browser-local decoder feasible without weakening privacy or security?

No implementation, runtime validation, security audit, or user validation is claimed in this draft.


## 11. Conformance test plan (added 2026-12-22)

See:
- `applications/vdcc-0.1-test-vectors.json`
- `applications/vdcc-0.1-conformance-test-plan.md`

The test vector records the canonical UTF-8 bytes, byte length (361), and SHA-256 for the ASCII example. Negative cases cover wrong digest, unsupported version, unknown fields, duplicate keys, and the important fact that changing author/license metadata does not invalidate the current content-only digest.

### Strict JCS requirement
Implementations must use an RFC 8785-conformant JCS implementation, including UTF-16 code-unit ordering of property names, ECMAScript-compatible number serialization, and exact string code points. A generic JSON serializer with lexicographically sorted keys is not automatically JCS-compliant. The simple ASCII example is not sufficient to prove Unicode or number conformance.

### Import result wording
Avoid returning a generic `verified` result. After schema and digest checks, the most that 0.1 establishes is `STRUCTURALLY_VALID_CONTENT_INTEGRITY_CHECKED_UNAUTHENTICATED`. Author attribution and outer metadata remain unauthenticated. Duplicate JSON member names must be rejected before schema validation.

### JSON Schema format checks
The schema uses `format` annotations for date-time and URI. An implementation must enable the JSON Schema 2020-12 format-assertion behavior (or explicitly enforce those semantics separately); merely loading a schema validator may treat formats as annotations and accept invalid values.

### Character versus byte limits
Schema `maxLength` constraints count characters, not serialized UTF-8 bytes. They do not establish that an object fits a visual code. Measure raw input bytes, canonical content bytes, complete envelope bytes, and transport framing separately.
