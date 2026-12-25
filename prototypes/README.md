# VDCode Prompt clickable product model v0.1

This is a standalone, dependency-free HTML concept model for reviewing the first Prompt product workflow.

## Open it

Open `VDCode-Prompt-clickable-model-v0.1.html` in a current desktop browser. It has no CDN, remote fonts, external scripts, server endpoint, account requirement, or network call.

## What works in this model

- Create / Decode / About navigation.
- Prompt editing and a live UTF-8 byte count.
- Strict UTF-8 text-file import, retaining original bytes while untouched.
- The current experimental 3,313-byte source boundary and oversize rejection feedback.
- Local image-file selection metadata in the Decode view.
- Plaintext/privacy explanations and inert-content wording.

## What is deliberately not implemented

- M001 encode/decode integration.
- A generated VDCode pattern or fabricated success state.
- Copy/save of decoded content.
- Password mode, custom encryption plugins, accounts, cloud sync or marketplace.

The Generate action explains the integration boundary; it does not create an image. The Decode view never fabricates recovered text. This is a UX concept prototype, not a working codec client or a production release.

## Product and safety constraints

- Plain mode is explicitly not encrypted.
- No prompt content is sent to a server.
- Decoded prompts remain inert text.
- Do not change M001 or the production clients based solely on this concept.
- Production UI redesign remains gated by the BOM/CRLF, decode-state, export and Windows baseline acceptance work.
