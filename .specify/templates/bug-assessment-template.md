# Bug Assessment: [Short Name]

- Issue: #[number]
- Status: Unassessed | Reproduced | Cause confirmed | Hypothesis only | Blocked
- Assessor: [role/agent]
- Base SHA inspected: [full SHA]
- Affected version/platform: [...]

## Symptom

- Expected:
- Actual:
- User impact/severity:
- First known occurrence / regression window:

## Reproduction

1. [...]
2. [...]

- Reproduction result: Reproduced | Intermittent | Not reproduced
- Minimal reproduction or fixture:
- Logs, screenshots, CI runs, and exact commands:

## Repository investigation

- Files/functions inspected:
- Relevant code path and state transitions:
- Existing tests and why they missed the symptom:
- Confirmed observations:

## Root-cause analysis

- Confirmed cause (only if evidence supports it):
- Competing hypotheses:
- Evidence that distinguishes them:
- Unknowns and confidence:

## Fix constraints and scope

- Smallest safe change:
- Required compatibility/security invariants:
- Explicit non-goals:
- Regression test that must fail before the fix and pass after:

## Verification plan

- Reproduction test:
- Regression suite:
- Platform/environment matrix:
- Lifecycle, malformed-input, and failure cases:
- Required evidence and final-head SHA:

## Assessment verdict

VERIFIED-CAUSE | LIKELY-CAUSE | UNKNOWN | BLOCKED

Explain why. A code change is not a diagnosis, and an untested hypothesis must remain labeled as such.
