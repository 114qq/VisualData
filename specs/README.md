# Feature specifications

This directory stores product feature specifications and material behavior-change artifacts. It complements, rather than replaces, the scientific research system under `research/`.

## Layout

Create one directory per GitHub issue or approved feature:

```text
specs/<issue-number>-<short-name>/
  spec.md
  plan.md
  tasks.md
  research.md       # optional
  data-model.md     # optional
  quickstart.md     # optional
  contracts/        # optional
```

Use the templates in `../.specify/templates/`. Keep the GitHub issue as the task's canonical ID and link it from every artifact.

## What belongs here?

- Product behavior, user workflows, UI, file handling, packaging, platform support, and versioned application features.
- Material changes that need an explicit user-facing contract and acceptance criteria.

## What stays in research/?

- Scientific hypotheses, algorithm studies, theoretical models, experiment plans, seed manifests, raw outputs, and reproducibility audits.
- Existing research tasks continue to follow `research/README.md`, `RESEARCH_STATE.md`, and `collaboration/PROTOCOL.md`.

A product feature may link to research evidence, and a research result may justify a future feature spec. Do not duplicate raw experiment records here.

## Lifecycle

1. Draft the spec from the issue and inspect the current code.
2. Resolve high-impact questions with the owner; record approval.
3. Write and review the technical plan.
4. Derive dependency-ordered, requirement-linked tasks.
5. Implement on an isolated branch and record evidence.
6. Converge against the spec, plan, tasks, and final-head test results.

Do not create empty artifacts. Keep the exact base SHA, status, owner, and issue link in each document. Do not rewrite historical decisions or remove failed verification evidence.
