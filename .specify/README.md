# VisualData AI Development Workflow

**Status:** Proposed for repository adoption. This is a lightweight, provider-neutral adaptation inspired by [GitHub Spec Kit](https://github.com/github/spec-kit), not a fork or vendored copy.

## Why this exists

VisualData has several distinct kinds of work: product features, bug fixes, research experiments, and early ideas. They should not all use the same heavyweight process. The repository must remain the durable source of truth when GPT, Codex, or another agent takes over.

This workflow adopts Spec Kit's useful separation of **constitution → specification → plan → tasks → implementation → convergence**, plus independent bug-fixing and idea-assessment entry points.

**No CLI or runtime dependency is required.** The stage names below are workflow instructions for any coding agent, not executable slash commands. Do not install `specify-cli`, add an agent integration, or import Spec Kit code without a separate maintainer decision.

## Choose the right entry point

| Work type | Start here | Required outcome |
| --- | --- | --- |
| New product capability or material behavior change | Feature SDD | Testable spec, technical plan, ordered tasks, verified implementation |
| Existing behavior is broken | Bug workflow | Evidence-backed diagnosis, scoped fix, regression verification |
| An idea may or may not be worth building | Idea assessment | GO, NEEDS-CLARIFICATION, or STOP decision |
| Algorithm or scientific experiment | Existing `research/` process | Predeclared method, reproducible run, retained evidence and limitations |

These are independent entry points. A bug does not need a full feature spec, and an idea should not become implementation work before its assessment says GO. Research continues to follow `research/README.md`, `RESEARCH_STATE.md`, and `collaboration/PROTOCOL.md`; do not duplicate experiment records under `specs/`.

## Feature workflow

Create one folder per material feature or change:

```text
specs/<issue-number>-<short-name>/
  spec.md          # what and why; testable requirements
  plan.md          # how; architecture and technical decisions
  tasks.md         # ordered, traceable implementation work
  research.md      # optional: evidence for unresolved technical choices
  data-model.md    # optional: entities and invariants
  quickstart.md    # optional: repeatable acceptance/smoke procedure
  contracts/       # optional: file formats, APIs, interfaces
```

1. **Specify** — Read the GitHub issue and inspect the existing product. Describe the user problem, goals, non-goals, scenarios, functional/non-functional requirements, compatibility constraints, and measurable acceptance criteria. Keep implementation choices out of the spec unless they are existing invariants.
2. **Clarify** — Resolve high-impact ambiguity with the owner. Record assumptions and decisions. Do not silently invent product behavior or continue past a decision that changes data compatibility, security, or scope.
3. **Plan** — Pin the base commit; inspect current code and tests; compare technical options; document architecture, interfaces, data flow, platform limits, security/privacy implications, migration/rollback, and the test strategy. Mark unknowns explicitly.
4. **Tasks** — Derive small, verifiable tasks from requirements and plan sections. Give each task an ID, owner/agent role, dependencies, affected area, and verification evidence. Mark `[P]` only when tasks can safely run independently and do not contend for the same files or mutable resources.
5. **Implement** — Work on an isolated branch. Follow the approved plan; do not expand scope opportunistically. Update task status and record commands, exit codes, test output, commit SHA, and limitations as work proceeds.
6. **Converge** — Independently compare the actual code and test evidence against every requirement, acceptance criterion, plan decision, and task. Run the relevant tests from the current head. Report one of:
   - `CONVERGED`: all in-scope requirements and acceptance criteria are implemented and verified;
   - `PARTIAL`: some work is complete, but named requirements or evidence remain;
   - `BLOCKED`: a dependency, ambiguity, failure, or missing environment prevents verification.

Convergence is an audit, not a claim that a PR is merged or released. If gaps remain, append clearly identified follow-up tasks to `tasks.md`; do not erase history or rewrite a requirement to make the implementation appear complete. If everything is satisfied, do not add an empty convergence section.

### Artifact rules

- `spec.md` is the source of product intent for that feature. Every requirement must be testable and have a stable ID.
- `plan.md` records implementation decisions and their rationale. Record alternatives considered and why they were rejected.
- `tasks.md` maps tasks to requirement IDs. Completed tasks retain their evidence; do not mark a task complete merely because code was written.
- Optional artifacts are created only when useful. Do not generate empty boilerplate files.
- When scope changes, update the spec first with owner approval, then reconcile the plan and tasks.
- A feature is not converged while a required test is missing, a high-severity risk is unresolved, or a claimed platform has no evidence.

## Independent bug workflow

Use this when existing behavior violates an expected behavior or contract:

1. **Assess** — Reproduce the symptom if possible; record expected vs actual behavior, environment, logs, minimal reproduction, impact, and evidence-backed root-cause analysis. Distinguish confirmed cause from hypothesis.
2. **Fix** — Make the smallest scoped change that addresses the confirmed cause. Keep a regression test for the original symptom.
3. **Test** — Re-run the original reproduction and relevant regression/suite tests from the final commit. Record failures and untested conditions.

Store records under `.specify/bugs/<slug>/`:
- `assessment.md`
- `fix-plan.md`
- `verification.md`

A fix is `VERIFIED` only when the original symptom is demonstrably resolved on the final head. Otherwise report `PARTIAL` or `FAILED`; never infer success from a code diff alone.

## Independent idea-assessment workflow

Use this before committing to an uncertain feature:

1. **Intake** — Capture the idea and its source without judging or solutionizing it.
2. **Research** — Gather evidence, user/problem context, existing alternatives, constraints, and unknowns.
3. **Define** — State the actual problem, target users, desired outcome, and measurable success signals.
4. **Shape** — Compare options, including doing nothing; assess cost, risk, feasibility, and dependencies.
5. **Decide** — Record `GO`, `NEEDS-CLARIFICATION`, or `STOP` with reasons and evidence.

Store records under `.specify/assessments/<slug>/`: `intake.md`, `research.md`, `definition.md`, `options.md`, and `decision.md`. Only a GO decision is handed off to the feature workflow. A documented STOP is a successful assessment outcome.

## Multi-agent and GitHub operating rules

- GitHub Issues are the canonical task IDs; specs and evidence live in the repository; PRs are the review boundary.
- Read `AGENTS.md`, this guide, the project constitution, the relevant issue, and the exact source files before acting.
- Use separate branches/worktrees for concurrent agents. Follow `collaboration/PROTOCOL.md`; do not overwrite another agent's work.
- Assign roles explicitly: product/architecture owner, implementer, experiment runner, independent reviewer, maintainer. One agent cannot claim independent review of its own work.
- Agents must hand off exact branch, base/head SHA, changed files, commands, exit codes, CI links, evidence locations/hashes, failures, limitations, and next action.
- Never claim a build, test, experiment, commit, push, or review happened unless its result is observable.
- No agent may merge, publish, change a stable wire format, or change user-approved product scope without the required human/maintainer approval.
- For dependent PRs, state the parent/base PR and rerun affected CI after rebasing. A green result from an older SHA does not validate a newer head.

## Project constitution

The non-negotiable principles are in [`memory/constitution.md`](memory/constitution.md). Templates are in [`templates/`](templates/). Feature artifact layout is described in [`../specs/README.md`](../specs/README.md).

## Adoption note

This repository adopts the workflow concepts, not the Spec Kit CLI, code, or vendor-specific slash-command integration. The reference project was inspected at commit `571736d35db0f0611f2faf90bc0703f2eb632670` on 2026-12-28. Re-evaluate the upstream project before adopting future tooling or extensions.
