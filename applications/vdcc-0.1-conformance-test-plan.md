# VDCC 0.1 conformance and negative-test plan

**Status:** test specification only; no validator implementation or full schema validation is claimed.

## 1. Validation pipeline

A conforming importer should execute these checks in order:

1. Enforce an application-configured raw UTF-8 byte ceiling before parsing.
2. Parse JSON while rejecting duplicate object member names at every nesting level.
3. Check `format == "vdcc"` and exact supported version `0.1`.
4. Validate against the pinned Draft 2020-12 schema, with format assertion enabled for date-time and URI fields.
5. Enforce semantic constraints not fully expressed by the schema (including RFC 3339 timestamp policy and any cross-field rules).
6. Canonicalize `content` with RFC 8785 JCS and calculate SHA-256.
7. Compare digest in constant-time where the implementation environment supports it; reject mismatch.
8. Show a safe, escaped preview. Do not execute, fetch, or invoke anything.

## 2. Required positive tests

- Example file validates against the pinned schema.
- Example content canonicalizes to the exact UTF-8 byte string in `vdcc-0.1-test-vectors.json`.
- Example content hashes to the documented SHA-256.
- Empty optional arrays and omitted optional fields behave consistently.
- Non-ASCII prompt body round-trips byte-for-byte without normalization.
- Boundary values at every declared string/array maximum are handled consistently.
- Serialized UTF-8 byte length is measured separately from JSON Schema character lengths.

## 3. Required negative tests

- Wrong digest.
- Unsupported version.
- Unknown top-level and nested properties.
- Missing required fields and wrong JSON types.
- Duplicate keys at root and nested levels.
- Invalid date-time and invalid URI when format assertion is enabled.
- Oversized raw JSON before parsing.
- Excessive nesting / parser resource exhaustion.
- Invalid UTF-8.
- Digest computed over the wrong scope (whole envelope, pretty-printed JSON, or noncanonical JSON).
- Content altered while digest remains unchanged.
- Metadata altered while content digest remains unchanged: this must demonstrate the current 0.1 limitation, not be mistaken for authentication.
- Prompt containing hostile instructions, script-like text, or URLs: importer must display as inert text and never execute or fetch it.

## 4. Error contract

Import must return a stable machine-readable failure category and must not return partially trusted content:
- `INPUT_TOO_LARGE`
- `INVALID_UTF8`
- `JSON_PARSE_ERROR`
- `DUPLICATE_KEY`
- `UNSUPPORTED_FORMAT`
- `UNSUPPORTED_VERSION`
- `SCHEMA_INVALID`
- `SEMANTIC_INVALID`
- `DIGEST_MISMATCH`

Only after all required checks pass may the application return `STRUCTURALLY_VALID_CONTENT_INTEGRITY_CHECKED_UNAUTHENTICATED`. Avoid a generic `verified` label because the content digest does not authenticate the author or outer metadata.

## 5. Size accounting

Report at least:
- raw input UTF-8 bytes;
- canonical content UTF-8 bytes;
- complete serialized VDCC UTF-8 bytes;
- metadata overhead;
- visual transport payload bytes after any transport-specific framing.

Do not compare schema `maxLength` (characters) directly with M001 byte capacity. Never silently truncate. An oversize object must fail with an explicit size error or move to a separately specified fragmentation format.

## 6. Completion criteria

The format is not ready for implementation acceptance until:
- positive vectors pass in two independent implementations;
- every negative vector fails with the expected category;
- JSON Schema validation is run with format assertion enabled;
- JCS behavior passes the official RFC 8785 vectors, including Unicode and number edge cases;
- byte limits and duplicate-key behavior are documented;
- no test silently executes or fetches payload content.

These are proposed acceptance criteria, not results already achieved.
