---
name: delegation-brief-craft
description: "Use when writing a brief for one subagent task."
version: 1.0.0
author: the agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [delegation, delegate_task, brief, subagent, orchestration, prompts]
    related_skills: [delegation-lane, dynamic-workflow]
---
# Delegation Brief Craft
## Overview

A delegation brief is an immutable execution contract between an orchestrator and an isolated subagent, not conversational chat. In the agent multi-agent runtime, `profile="<role>"` handles persona, system prompt, and baseline policy injection via the knowledge server child resolution. The brief is strictly task-scoped: work, boundaries, input precedence, observable acceptance, and specialist adapter.

**Declarative, not scripted (Karpathy, 2026).** Agents finish large work from a short goal when the result can be verified. Write TASK as the end state and CHECKS as the command that proves it. Do not dictate step-by-step procedure the child can work out. When the work pushes one number, hand the child a `program.md` per skill `autoresearch-loop` instead of a long brief body.
## Brief slots

The brief uses five slot names, in this order:

TASK
OUTCOME
SCOPE
INPUTS
CHECKS

## Goal versus context split

`goal` holds only the task contract: TASK, FIRST ACTION, OUTCOME.
`context` holds everything the child needs to execute: SCOPE with In: and Out:, DECISIONS YOU CANNOT READ FROM THE REPO, INPUTS, CHECKS, BUDGET, STOP AND ASK, REPORT, DIALS with SPECIFICITY: and HARNESS:, and the profile ADAPTER header (for example `ENGINEER ADAPTER (the profile name in caps)`).
Each header must be alone on its line.
Do not put one-line `TASK 01: ...` strings in `goal` or put task headers in `context`.

## Read-only short form

For tasks that change no files outside scratch, put `MODE: read-only` alone in `context` and keep only `TASK` and `OUTCOME` in `goal`, `INPUTS`, `CHECKS` and `REPORT` in `context`.
Lite is only for read-only tasks: a write task must use the full form, never `MODE: read-only`.


## When to Use

- Composing any task prompt passed to `delegate_task` (`tasks=[{"goal": ..., ...}]`).
- Orchestrating multi-agent workflows, fan-outs, or phase boards across the agent specialist profiles.
- Translating architectural plans into bounded, single-responsibility subagent assignments.
- Auditing delegation prompts for missing boundary or verification constraints.

**Prerequisites:** Native `delegate_task` tool available; verified target profile (`engineer`, `verifier`, `architect`, `designer`, `researcher`, `academic`).
## Report Contract

Three rules for every child report:

1. **Self-contained.** Written for someone who did not watch it work. No working shorthand, no reasoning fragments, no "as discussed above."
2. **Keeps failure evidence.** Failed commands, error text, and dead ends stay in. The next agent needs them more than it needs a tidy story.
3. **Never ends on a suggested next step.** "You could now run X" is not a deliverable. Either run it or report the concrete blocker.
## Full detail (moved verbatim)

Deep procedures live in `references/`. Open one only when its task applies:

- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-runtime-scaffolding.md') — open when validating the live delegate schema.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-drafting-rules.md') — open for the brief drafting rules.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-specification-beats-prohibition.md') — open when a brief needs positive specification.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-first-action-contract.md') — open when writing the first action of a brief.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-ambition-calibration.md') — open when choosing a brief ambition line.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-self-grading.md') — open when tempted to let a child self-grade.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-match-specificity.md') — open when matching specificity to the lane.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-fast-path-boundedness.md') — open when keeping a brief bounded.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-specialist-selection-matrix.md') — open when picking a specialist profile.
- Full detail: skill_view(name='delegation-brief-craft', file_path='references/moved-failure-patterns.md') — open when auditing failure patterns and transcripts.

Full detail: `references/full-detail.md` — sections: The Canonical Brief Schema.

## Reference index
`references/index.md` lists every supporting file with when to open it; `references/full-detail.md` carries the full-depth detail when the short form is not enough.
