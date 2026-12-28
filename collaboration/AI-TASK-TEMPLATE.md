# AI task template

Use one bounded task per issue/PR. Copy this template into a GitHub issue or task handoff.

## Task identity

- Issue / task ID:
- Workstream / priority:
- Agent role (planner / implementer / runner / reviewer):
- Provider / model / version (or unknown):
- Base branch and exact base SHA:
- Target branch:
- Current PR head SHA (for review tasks):

## Goal

One sentence describing the intended result.

## In scope

- Exact files, modules, docs or workflows that may change.
- Required behavior and compatibility constraints.

## Out of scope / prohibited

- Files or formats that must not change.
- No unrelated refactors.
- No secrets, private prompts, credentials, tokens or session cookies.
- No merge, release, destructive operation or security-sensitive implementation without owner approval.
- Reviewers must not silently edit or overwrite the implementer's branch.

## Acceptance criteria

1. Observable expected behavior.
2. Tests and evidence required.
3. Compatibility and negative cases.
4. Documentation and handoff updates required.

## Execution record

- Source commit(s):
- Files changed:
- Commands actually run:
- Exit codes:
- Environment:
- CI / artifact URLs:
- Artifact hashes:
- Failures and negative results:
- Evidence status:
- Known limitations:

## Return format

1. Summary.
2. Exact branch, base SHA and head SHA.
3. Changed files or reviewed file/line references.
4. Tests actually executed/inspected and results.
5. CI/artifact links and hashes.
6. Risks, unresolved questions and deviations.
7. Evidence state.
8. Next smallest task.

Do not write “passed” for a planned or unexecuted test. The reviewer must verify evidence independently.
