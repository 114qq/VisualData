# Product scope decision — VDCode Prompt v0.1

**Decision owner:** Project owner  
**Decision date:** 2026-12-22  
**Status:** approved direction for the first application prototype

## Decision

For the first user-facing application, do **not** introduce the VDCC structured envelope, JSON Schema, canonical JSON, metadata, author/license fields, signatures, or a separate validation framework.

The first product is intentionally simple:

> Take the user's original prompt text, encode its exact UTF-8 bytes into the existing VDCode payload, and decode those bytes back to the original text without changing content.

The payload is the prompt itself, not a JSON wrapper around the prompt.

## User flow

1. User pastes or loads a prompt as plain text.
2. The application encodes its UTF-8 bytes through the existing M001 encoder/card generator.
3. The user shares the generated VDCode image.
4. The recipient decodes the image.
5. The application reconstructs the original UTF-8 bytes and displays/copies the original prompt.

No prompt execution, AI tool invocation, URL fetching, hidden instruction processing, or automatic import is part of this workflow. Decoded content is displayed as inert text.

## Exact-preservation rules

- Preserve the exact Unicode code points and text sequence supplied by the user.
- Do not trim leading/trailing whitespace.
- Do not normalize NFC/NFD.
- Do not convert CRLF to LF or otherwise rewrite line endings.
- Do not alter tabs, blank lines, punctuation, spaces, Markdown, code fences, emoji, or non-Latin text.
- UTF-8 is the initial text encoding. Invalid UTF-8 input must be rejected or explicitly handled before encoding; never silently replace bytes.
- A UTF-8 BOM, if present in the source bytes, must be preserved in the round trip; the UI may warn that it is present but must not strip it silently.
- Decoding success means byte-for-byte payload recovery and valid UTF-8 decoding, not source identity/authorship or safety.
- Never silently truncate. If the prompt exceeds the verified payload limit, show the measured size and reject it for the single-image MVP. Multi-image fragmentation is a later, separately scoped feature.

## Scope for the first MVP

In scope:
- plain text input;
- encode into existing M001 payload without changing M001 wire format;
- render a VDCode image using the existing generator;
- decode a supported VDCode image;
- restore and copy the exact original prompt;
- show payload byte count and explicit oversize errors;
- test ASCII, Chinese, mixed-language text, emoji, Markdown, code, blank lines, leading/trailing whitespace and line-ending preservation.

Out of scope for this MVP:
- VDCC envelope and JSON Schema validation;
- title/tags/author/license/variables metadata;
- signatures, encryption, password protection or claims of confidentiality;
- marketplace, accounts, cloud sync, comments, likes or subscriptions;
- multi-image chunking;
- claims of reliable social-media compression, arbitrary phone-camera scanning, printing or photography.

## Acceptance criteria

1. For each supported test prompt, encode then decode and compare original and recovered UTF-8 byte arrays exactly.
2. Include tests for Chinese, emoji, combining characters, tabs, CRLF/LF, blank lines, Markdown and leading/trailing whitespace.
3. Verify payload SHA-256 before and after round trip as a diagnostic; this does not authenticate the sender.
4. Test the actual single-image byte boundary using the complete prompt bytes and current implementation. Do not use the theoretical M001 ceiling as an automatically accepted product limit.
5. Oversize inputs fail clearly with no truncation.
6. Decoded text is displayed inertly and never automatically executed.
7. Report software tests separately from physical print/photo/channel tests.

## Status of previous VDCC work

The VDCC 0.1 schema, example, digest vectors and conformance plan are retained as exploratory research artifacts, but are **deferred and not part of the first Prompt MVP**. They must not be treated as current implementation requirements or as an approved complexity for the initial product. Revisit only if users demonstrate a need for structured metadata, portable workflow fields, signatures, or other package features.

## Change control

This decision narrows the P03.1 MVP. It does not change M001 wire format, decoder defaults, or the long-term goal of developing additional application families. Any change to M001 or introduction of multi-image fragmentation requires a separate proposal and approval.
