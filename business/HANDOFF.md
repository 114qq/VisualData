# Handoff #100 · 2026-12-29

Codex (OpenAI) worked from main `71940589dad9eb58b82ce35c24534aff9ed3f761` on `ai/codex/100-commercial-audit-20261229`. This is a read-only technical audit and a proposal for owner discussion. Independent review, legal advice, interviews and any commercial implementation remain open.

- [Business model](VDCode-BUSINESS-MODEL-v0.1.md) keeps present Create, Read, exact verification, comparison and existing command-line use available. Test the value of a local queue and retry report first.
- [Licensing boundary](VDCode-LICENSING-BOUNDARY-v0.1.md) records the three source trees, dependency notices, official references, gaps and questions for counsel. Prioritize a separate review of what the Windows and Web ZIP recipients actually receive before wider distribution.
- [Interview plan](VDCode-PRICING-VALIDATION-v0.1.md) includes proposed stop criteria. No observed demand or prices are claimed.

## Reproduction

See [method](evidence/method.md), [source and ZIP inventory](evidence/audit.txt) and [history and version checks](evidence/details.txt). Use the exact Git revisions in a repository containing the preview refs, and the two outer ZIPs whose hashes appear in the log. The dependency inventory was rerun from the pinned Git objects and compared for equality. The supplied ZIPs are time-limited and are not copied into the repository. The two version strings for OpenSSL files and Windows runtime file version come from Windows file properties after byte checks against the archives.

Engineering observations cover filename and text searches, reachable authors, AST import candidates, archive paths, metadata, selected license text and binary hashes. No runtime behavior was inferred from the presence of a file. Missing dynamic imports, manually copied code, nested binaries, platform-specific conditions and contributor agreements need further review. This is a partial inventory, with no claim of license compliance, exhaustive dependency discovery or scientific experimentation.

The primary Apache text, ASF FAQ and linked upstream materials were checked on 2026-12-29. An additional direct OpenSSL Apache-text URL failed in the web reader. The official [version-specific licensing page](https://openssl-library.org/source/license/) and Apache text supplied the relevant information. No rights, copyright headers, product code, protocol, sales systems or other PRs were changed. See [manifest](manifest.json) for commands and hashes.
