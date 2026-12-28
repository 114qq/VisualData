# VisualData project handoff / 跨 AI 项目接力

**Snapshot date:** 2026-12-28  
**Repository:** https://github.com/114qq/VisualData  
**Default branch:** `main`  
**Snapshot base SHA:** `71940589dad9eb58b82ce35c24534aff9ed3f761`  
**AI Continuity governance PR:** [#92](https://github.com/114qq/VisualData/pull/92) (Draft; review pending)  
**Repository visibility:** Public — never place secrets, private prompts, credentials or sensitive user data in this repository.

> This is a dated handoff snapshot, not a live status API. Before acting, every incoming AI must re-check the current default-branch SHA, linked issues, PR base/head SHAs, workflow runs and artifacts. If anything differs, report the discrepancy and refresh the snapshot; do not blindly follow stale branch references.

## 1. Mission

VisualData / VDCode explores visual data encoding, transport and exact recovery. The product direction is to build a reliable, provider-independent information platform, beginning with a simple offline desktop application.

The canonical record is GitHub: source code, issues, PRs, decisions and test artifacts. AI chat histories are temporary work sessions, not project memory.

## 2. Current priority order

### P0 — Ship VisualData 0.1 original workflow

**Owner-approved scope:** Create a PNG from UTF-8 text or arbitrary file bytes → save/share the original PNG file → Read it on another supported device → recover and save the exact original bytes.

- Product issue: [#53](https://github.com/114qq/VisualData/issues/53)
- Current product PR: [#73](https://github.com/114qq/VisualData/pull/73)
- Product branch: `codex/visualdata-012-copy-product`
- Product head recorded at snapshot: `fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e`
- Child documentation PR: [#87](https://github.com/114qq/VisualData/pull/87), based on #73, Draft.
- Fixed M001 rev-0; single-card payload limit 3313 bytes. Empty file is valid; 3314 bytes must be rejected.
- Last recorded CI evidence: #73 had 10/10 successful checks; #68 clipboard QA 2/2; #82 offline self-check 2/2. Recheck live status before citing these as current.
- **Not yet signed off:** owner-operated clean-machine GUI acceptance, real Windows/Linux desktop use, 100%/125%/150% DPI, and actual original-file transfer between two physical devices/accounts.

Do not change M001 rev-0, broaden P0, or claim release acceptance without owner sign-off.

### P1 — AI Continuity: cross-provider and cross-account handoff

- Product direction: [#91](https://github.com/114qq/VisualData/issues/91)
- Reuse existing [AGENTS.md](../AGENTS.md), [collaboration protocol](PROTOCOL.md) and [experiment handoff template](HANDOFF.md). Do not create a duplicate multi-AI system.
- This PR adds project-level handoff/state/decision templates. The first usable version should work by copy/paste with ChatGPT, Gemini, Claude or a different account; no provider API is required.
- Provider adapters and multi-agent orchestration are later stages, after universal handoff has been validated.

### P2 — GitHub encrypted-artifact pilot

- Product direction: [#90](https://github.com/114qq/VisualData/issues/90)
- Security research: [#70](https://github.com/114qq/VisualData/issues/70) and Draft [#72](https://github.com/114qq/VisualData/pull/72).
- Broad project-wide encryption is deferred. The first proposed application after P0 is deliberately narrow: protect small, non-credential project artifacts locally, wrap the ciphertext in the reviewed envelope, encode it into a VDCode PNG, and store only that PNG in GitHub.
- The encryption RFC is still a proposal. No approved crypto profile or protected-mode implementation exists. Do not claim encrypted VDCode is ready.
- M001 rev-0 remains unchanged. At the proposed profile-1 overhead, theoretical one-card plaintext capacity is 3235 bytes with no encrypted filename, or 2980 bytes with a 255-byte filename. These are design calculations, not implementation results.
- Never commit API keys, tokens, passwords, recovery codes, private keys or session credentials—even encrypted—as a normal workflow. Use GitHub Secrets or a dedicated secret manager for automation credentials.
- Public repository ciphertext is downloadable; filenames/paths, file sizes, commit history and timestamps may reveal metadata. Encryption does not make a public repository private.

### P3 — Natural environment information research

- [R017 issue #88](https://github.com/114qq/VisualData/issues/88)
- [Draft research PR #89](https://github.com/114qq/VisualData/pull/89)
- Research only. Do not delay P0.

## 3. Roles and authority

- **Human owner:** final authority for priorities, scope, protocol changes, merges, releases and security-sensitive decisions.
- **Product/architecture lead AI (currently GPT):** clarify requirements, define direction and acceptance criteria, coordinate work, independently review design/evidence and report risks.
- **Implementation AI (currently Codex):** inspect repository, implement bounded tasks, debug, run tests, package and commit through focused branches/PRs.
- **Independent reviewer:** inspect a different agent's work and evidence. An agent must not claim independent review of its own changes.
- Roles are functional, not tied to a vendor. Another provider/account may take any role if the owner assigns it.

## 4. Mandatory handoff workflow

1. Read [AGENTS.md](../AGENTS.md), this file, [PROJECT-STATE.json](PROJECT-STATE.json), [DECISIONS.md](DECISIONS.md) and [PROTOCOL.md](PROTOCOL.md).
2. Check the current remote `main` SHA and all relevant issue/PR base/head SHAs. Do not assume the snapshot is current.
3. Read only the files linked to the active task; do not ingest hundreds of chat messages by default.
4. State what is confirmed, stale, unknown and blocked.
5. Continue the smallest unfinished task that respects P0 and owner decisions.
6. After work, update project handoff/state and the task-specific handoff; record exact commits, files, commands, exit codes, CI URLs, artifacts and hashes.
7. Do not mark a task complete because a plan or code change exists. Evidence status must be explicit.

## 5. Quick-switch prompt

Copy this prompt into a fresh AI conversation or a different account:

> You are taking over the VisualData project. Treat the GitHub repository as the canonical source of truth, not prior chat history. First read AGENTS.md, collaboration/PROJECT-HANDOFF.md, collaboration/PROJECT-STATE.json, collaboration/DECISIONS.md and collaboration/PROTOCOL.md. Then verify the live main SHA and the current base/head SHAs and statuses of the active PRs/issues. Do not assume this handoff snapshot is current. Summarize: (1) owner-approved priorities, (2) current confirmed state and evidence, (3) stale or unknown items, (4) prohibited changes, and (5) the single smallest next action. P0 is VisualData 0.1 original PNG Create → original-file transfer → Read → byte-exact recovery. Preserve M001 rev-0 and its 3313-byte limit. Do not merge, release, change formats, implement encryption or store secrets without explicit owner approval. Use a focused branch/PR, record exact SHAs and actual test evidence, and update the handoff before ending.

## 6. Current next actions

1. Codex: review this governance/handoff PR; reconcile it with existing collaboration instructions rather than duplicating them.
2. Codex: keep P0 #53/#73 as the implementation focus; resolve any remaining candidate/package/CI issues and produce a concise owner acceptance report. Do not merge.
3. Owner: perform the manual acceptance in #87's checklist on real machines; report failures with package SHA and OS/DPI details.
4. After P0 acceptance: refine the small GitHub encrypted-artifact pilot under #90/#70/#72 and request independent security review before implementation.
5. Validate AI Continuity by giving this packet to a fresh AI/provider/account with no prior chat history and measuring takeover time and missing context.

## 7. Evidence labels

Use only:
- `proposed`
- `implemented-unexecuted`
- `executed-with-artifacts`
- `independently-reproduced`
- `reported-only`

A successful hosted CI run is not proof of clean-machine manual acceptance. A design RFC is not an implemented encryption feature. A PR marked mergeable is not owner approval.
