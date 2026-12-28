# Implementation Plan: [Feature Name]

- Issue: #[number]
- Spec: [relative path]
- Base branch and full SHA: [branch / SHA]
- Plan owner: [role/person]
- Status: Draft | Reviewed | Approved
- Target platforms: [explicit list]

## 1. Repository and current-state audit

- Files/modules inspected:
- Existing behavior and tests:
- Current architecture and constraints:
- Relevant open PRs or dependent branches:
- Findings that affect the spec:

## 2. Technical context

- Language/runtime/engine versions:
- Dependencies and licenses:
- Build/package targets:
- Offline/network assumptions:
- Known platform API or permission constraints:
- Unknowns (must be resolved or explicitly accepted):

## 3. Design and data flow

Describe the component boundaries, lifecycle, state transitions, data flow, error handling, and ownership. Add diagrams when they clarify behavior.

## 4. Decisions and alternatives

| ID | Decision | Options considered | Evidence/source | Rationale | Revisit trigger |
| --- | --- | --- | --- | --- | --- |
| D-001 | [...] | [...] | [...] | [...] | [...] |

Do not present an untested assumption as a verified platform capability.

## 5. Data model, formats, and contracts

- Entities and invariants:
- Public/internal interfaces:
- Binary framing, versioning, byte order, and bounds:
- Compatibility and migration:
- Optional detailed artifacts: `data-model.md`, `contracts/`.

## 6. Security and privacy review

- Assets and trust boundaries:
- Threats and mitigations:
- Secret handling and logging:
- File/clipboard/network permissions:
- Fail-closed behavior:
- Deferred risks and approval required:

## 7. Test and verification strategy

| Requirement / AC | Test level | Test case | Platform/environment | Expected evidence |
| --- | --- | --- | --- | --- |
| FR-001 / AC-001 | Unit/Integration/E2E/Manual | [...] | [...] | command, log, CI link |

Include positive, negative, malformed, boundary, cancellation, concurrency, lifecycle, and cross-platform cases where relevant. Separate automated CI from manual acceptance and physical-channel validation.

## 8. Implementation phases

1. [Foundation / compatibility guard]
2. [Core behavior]
3. [Integration and UI]
4. [Regression, documentation, and packaging]

For each phase state deliverables, dependencies, and exit criteria.

## 9. Rollback and failure containment

- How to disable/revert the feature:
- Data migration reversal or compatibility fallback:
- Partial-write and recovery behavior:
- What must never be deleted or overwritten:

## 10. Constitution check

| Principle | Satisfied? | Evidence or justified exception |
| --- | --- | --- |
| Format/data compatibility | Yes/No | [...] |
| Security semantics | Yes/No/N/A | [...] |
| Evidence and reproducibility | Yes/No | [...] |
| Platform claims | Yes/No/N/A | [...] |
| User approval and release boundary | Yes/No | [...] |

Any unresolved MUST-level conflict blocks implementation until the owner resolves it.

## 11. Risks, dependencies, and unresolved questions

- [R-001] [...]
- [D-001] [...]
- [Q-001] [...]
