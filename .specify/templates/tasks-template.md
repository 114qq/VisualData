# Implementation Tasks: [Feature Name]

- Issue: #[number]
- Spec: [path]
- Plan: [path]
- Base SHA: [full SHA]
- Status: Not started | In progress | Converging | Converged

## Task format

Use one atomic, verifiable task per line:

`- [ ] T001 [P] [FR-001] Description; owner: Codex; depends: none; verify: test/path or command`

- `T###` is a stable task ID; never renumber completed tasks.
- `[P]` means safe to parallelize; omit it if tasks share files, mutable state, or ordering dependencies.
- Every task names its requirement/acceptance ID, owner/agent role, dependencies, and verification evidence.
- Mark complete only after the stated verification is observed on the current head. Add commit SHA or CI link in the task note.
- Keep failed attempts and blocked tasks visible; do not silently delete them.

## Phase 0 — Baseline and guardrails

- [ ] T001 [FR-...] Record base SHA, inspect current behavior, and establish baseline tests; owner: [...]; depends: none; verify: [...]

## Phase 1 — Foundations

- [ ] T002 [FR-...] [...]

## Phase 2 — User-facing behavior

- [ ] T003 [FR-...] [...]

## Phase 3 — Regression and convergence

- [ ] T004 [AC-...] Run the full relevant test matrix on the final head; owner: [...]; depends: T001-T003; verify: CI URL and logs.

## Dependency map

Describe safe parallel groups and the critical path. Never parallelize competing edits to the same file without an explicit integration owner.

## Evidence log

| Task | Final status | Commit SHA | Test/CI evidence | Limitation |
| --- | --- | --- | --- | --- |
| T001 | [...] | [...] | [...] | [...] |

## Convergence follow-ups (append-only)

Only add this section when the convergence audit finds real gaps. Append new task IDs; do not rewrite or delete prior tasks. If no gaps remain, leave this section absent and report CONVERGED.
