# Task and evidence index / 任务与证据索引

**Snapshot date:** 2026-12-28. Verify all statuses and SHAs live before acting.

## P0 — VisualData 0.1 original product

| Task | GitHub | Snapshot status | Acceptance / evidence |
|---|---|---|---|
| Deliver original Create → PNG file transfer → Read → byte-exact recovery | [#53](https://github.com/114qq/VisualData/issues/53) · [PR #73](https://github.com/114qq/VisualData/pull/73) | Candidate, Draft; head `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e` | M001 rev-0; 0–3313 bytes; 3314 rejected; exact binary recovery; offline Windows/Linux packages |
| Owner acceptance and integration audit | [PR #87](https://github.com/114qq/VisualData/pull/87) | Draft docs, based on #73 head | Manual checklist, artifact hashes, ancestry/integration map; does not approve merge |
| Clipboard QA | [PR #68](https://github.com/114qq/VisualData/pull/68) | Draft QA, head `ca22ae603852e2d2f4b50a5b829a32e18e97a94d` | Windows product clipboard; Linux external PNG → Paste only; re-pin after product source changes |
| Offline package self-check | [PR #82](https://github.com/114qq/VisualData/pull/82) | Draft QA, head `6ecc9b8ba43befebb544980d10338b602e7b1a64` | Seven-byte smoke only; re-pin after product source changes |

**P0 next action:** finish a safe integration audit and final candidate evidence refresh, then owner completes the manual checklist in PR #87. Do not merge/rebase/retarget the existing stacked PRs without explicit authorization.

## P1 — AI Continuity

| Task | GitHub | Snapshot status | Acceptance / evidence |
|---|---|---|---|
| Provider-neutral handoff design and templates | [Issue #91](https://github.com/114qq/VisualData/issues/91) · [PR #92](https://github.com/114qq/VisualData/pull/92) | Design PR, Draft | AI-HANDOFF, project state, decisions, task/evidence index, append-only handoff log, four handoff sizes, provider adapter sketch, fresh-provider test plan |
| Validate takeover | Same issue #91 | Not run | A fresh second provider/session consumes packet and completes a bounded read-only task; record time, missing context, repeated questions and false assumptions |
| Future command/UI | Deferred | Not implemented | "Prepare handoff / Switch AI" generates fresh packet from GitHub state; do only after manual handoff passes |

## P2 — GitHub encrypted-artifact pilot

| Task | GitHub | Snapshot status | Acceptance / evidence |
|---|---|---|---|
| Define narrow non-credential GitHub use case | [#90](https://github.com/114qq/VisualData/issues/90) | Design only | Small non-credential project artifacts; P0 first |
| Review envelope threat model/profile | [#70](https://github.com/114qq/VisualData/issues/70) · [Draft PR #72](https://github.com/114qq/VisualData/pull/72) | Proposal only | Independent crypto review, explicit owner approval, authenticated encryption, capacity preflight, cross-platform tests |
| Implementation | Not started | Not authorized | Never store API keys, tokens, passwords, recovery codes, private keys or cookies as repository artifacts |

## P3 — Exploratory research

- R017 natural-carrier study: [Issue #88](https://github.com/114qq/VisualData/issues/88), [Draft PR #89](https://github.com/114qq/VisualData/pull/89). Research only; must not delay P0.

## Evidence index

- P0 product candidate and hosted run: [workflow run #52238526536](https://github.com/114qq/VisualData/actions/runs/52238526536); package hashes in PR #87's owner acceptance kit are pinned to #73 head `fa44ce8` only.
- #73 recorded automated run set: [Linux desktop package](https://github.com/114qq/VisualData/actions/runs/52238526712), [Prompt regression](https://github.com/114qq/VisualData/actions/runs/52238526596), [Windows UI smoke](https://github.com/114qq/VisualData/actions/runs/52238526599), [desktop interchange](https://github.com/114qq/VisualData/actions/runs/52238526536), [Windows packaging study](https://github.com/114qq/VisualData/actions/runs/52238526513). Recheck live.
- Owner-operated GUI, DPI and real two-device file-transfer evidence: **not yet supplied**.
- AI cross-provider takeover experiment: **not yet run**.
- Encryption implementation/security audit: **not yet performed**.

## Updating this index

Use GitHub issues/PRs as the authoritative task records. This file is a navigational snapshot, not a replacement for live issue/PR state. Update exact refs and evidence links whenever a task changes materially; never infer completion from an open/mergeable PR.
