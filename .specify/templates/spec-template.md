# Feature Specification: [Feature Name]

- Issue: #[number]
- Status: Draft | Clarifying | Approved | Implementing | Converging | Converged
- Product owner: [role/person]
- Spec author: [agent/person]
- Base commit inspected: [full SHA]
- Last reviewed: [date]

## 1. Problem and context

What user problem exists today? Describe the current behavior and why it is insufficient. Link relevant issues, files, evidence, and prior decisions.

## 2. Goals

- [G-001] [Measurable user or product outcome]

## 3. Non-goals

- [NG-001] [Explicitly excluded behavior or platform]

## 4. Users and scenarios

### P1 — [Primary scenario]

- Given [initial context]
- When [user action]
- Then [observable result]
- Failure/edge behavior: [expected behavior]

### P2 — [Secondary scenario]

- Given ...
- When ...
- Then ...

## 5. Functional requirements

- [FR-001] The system MUST [observable behavior].
  - Rationale: [...]
  - Acceptance: [AC-001]
- [FR-002] The system MUST [...]

Every requirement must be specific, testable, and traceable. Avoid prescribing an implementation unless it is a compatibility or security invariant.

## 6. Non-functional requirements

- Reliability: [measurable target / failure semantics]
- Performance: [measurement method and target]
- Accessibility and localization: [...]
- Offline behavior: [...]
- Platform scope: [...]
- Privacy/security: [...]

## 7. Compatibility and data constraints

- Existing formats, versions, and byte-level invariants: [...]
- Capacity/framing constraints: [...]
- Migration and backward compatibility: [...]
- Unsupported or deferred cases: [...]

## 8. Acceptance criteria

- [AC-001] Given [...], when [...], then [...]. Verification: [test/manual evidence].
- [AC-002] [...]

Acceptance criteria must cover normal behavior, boundary cases, failure modes, and relevant compatibility. A platform claim needs platform-specific evidence.

## 9. Assumptions and open questions

| ID | Question or assumption | Impact if wrong | Owner | Resolution |
| --- | --- | --- | --- | --- |
| Q-001 | [...] | High/Medium/Low | [...] | Open |

## 10. Risks and dependencies

- [R-001] Risk, likelihood/impact, mitigation, owner.
- [D-001] External or upstream dependency.

## 11. Approval

- Product owner decision: Pending | Approved | Rejected
- Approved scope/version: [...]
- Date and decision link: [...]
