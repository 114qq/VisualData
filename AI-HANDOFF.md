# AI-HANDOFF — Start here

**Purpose:** let any AI provider, model or account resume VisualData without the original chat history.

> This is a compact entry point, not a live GitHub status feed. All refs below are a snapshot. Before acting, verify the current remote default-branch SHA, issue/PR status, base/head SHAs and workflow evidence. If they differ, stop and reconcile.

## Current mission

Build VisualData / VDCode as a reliable, offline-first visual data encoding and recovery product. GitHub is the durable project record; AI chats are temporary sessions.

## Priority order

1. **P0 — VisualData 0.1:** Create → save original PNG → transfer the original file → Read → recover exact original bytes. Preserve M001 rev-0 and the 3313-byte single-card limit. No new features may delay acceptance.
2. **P1 — AI Continuity:** provider/account-independent handoff, first as Markdown/JSON + copy/paste; no provider API or credentials in the first MVP.
3. **P2 — GitHub encrypted-artifact pilot:** narrow non-credential project files only, after P0 and independent security review. Envelope V1 is proposal-only.
4. **P3 — R017 natural-carrier research:** exploratory; does not block P0.

## Snapshot refs (2026-12-28)

| Item | Ref / status at snapshot |
|---|---|
| Default branch | `main` @ `71940589dad9eb58b82ce35c24534aff9ed3f761` |
| P0 product | [PR #73](https://github.com/114qq/VisualData/pull/73), branch `codex/visualdata-012-copy-product`, head `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e`, Draft |
| P0 acceptance docs | [PR #87](https://github.com/114qq/VisualData/pull/87), branch `gpt/visualdata-p0-acceptance-docs-20261228`, head `8ff15eede0af9cb5aace3f7a9adc0fcc0b246f28`, Draft |
| P0 clipboard QA | [PR #68](https://github.com/114qq/VisualData/pull/68), head `ca22ae603852e2d2f4b50a5b829a32e18e97a94d`, Draft |
| P0 offline self-check | [PR #82](https://github.com/114qq/VisualData/pull/82), head `6ecc9b8ba43befebb544980d10338b602e7b1a64`, Draft |
| AI Continuity | [Issue #91](https://github.com/114qq/VisualData/issues/91), [PR #92](https://github.com/114qq/VisualData/pull/92), branch `gpt/ai-continuity-governance-p0-20261228`, last-verified head `df1d0b8056cb6e0c8b098cc43eaa6562480d6cdf`, Draft; verify live |
| GitHub encrypted artifacts | [Issue #90](https://github.com/114qq/VisualData/issues/90), security research [#70](https://github.com/114qq/VisualData/issues/70), Draft RFC [#72](https://github.com/114qq/VisualData/pull/72) |
| R017 | [Issue #88](https://github.com/114qq/VisualData/issues/88), research PR [#89](https://github.com/114qq/VisualData/pull/89) |

## What is verified vs pending

- At the recorded #73 head, five latest fetched workflow runs were completed successfully; the earlier owner review records 10/10 checks on that exact head. Re-fetch before relying on this as current.
- Hosted Windows/Linux interchange tests cover byte-exact fixtures and over-capacity rejection. They are not real user-to-user transfer.
- Windows product-side Copy image is supported; Linux uses Save PNG.
- **Still pending:** owner-operated clean Windows/Linux machine acceptance, real original-PNG transfer between physical devices or independent accounts, 100%/125%/150% DPI checks, and explicit owner release approval.
- Encryption is not implemented. No crypto profile is approved.

## Required constraints

- Never change M001 rev-0 or silently alter existing payloads.
- Never commit secrets, credentials, private prompts, cookies, tokens, private keys or recovery codes to this public repository.
- Do not use browser-cookie scraping or automate consumer-account login.
- Do not merge, rebase/retarget shared PRs, close PRs, release, or implement crypto without owner approval.
- Never claim tests ran unless exact logs/artifacts prove it.

## Read next

1. [PROJECT-HANDOFF.md](collaboration/PROJECT-HANDOFF.md) — detailed current project snapshot and quick-switch prompt.
2. [PROJECT-STATE.json](collaboration/PROJECT-STATE.json) — machine-readable state.
3. [DECISIONS.md](collaboration/DECISIONS.md) — accepted owner decisions.
4. [TASKS.md](collaboration/TASKS.md) — priority task/evidence index.
5. [PROTOCOL.md](collaboration/PROTOCOL.md) — collaboration and handoff rules.
6. [SWITCH-AI-PROMPT.md](collaboration/SWITCH-AI-PROMPT.md) — quick, workstream, code-review and full-project prompts.

For one experiment, also read [HANDOFF.md](collaboration/HANDOFF.md) and [RESEARCH_STATE.md](../RESEARCH_STATE.md).

## Incoming AI response contract

Before editing, return only:
1. Current verified main SHA and relevant PR/issue states.
2. Any stale snapshot refs.
3. Owner decisions and prohibited changes understood.
4. One smallest next action for the assigned role.

Then work on the assigned task, record exact evidence, and update the handoff.
