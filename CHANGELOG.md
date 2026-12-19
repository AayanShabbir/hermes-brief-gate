# CHANGELOG

## 1.1.0

- Add the read-only lite brief form. A `context` line `MODE: read-only` accepts only `TASK` and `OUTCOME` in `goal` and `INPUTS`, `CHECKS` and `REPORT` in `context`.
- Sync the `delegation-brief-craft` test fixture with the live skill.
- Test the Python 3.9 and 3.12 matrix in CI and compile-check the source.

## 1.0.0

- Initial hardened gate: a `pre_tool_call` hook blocks `delegate_task` calls whose briefs do not follow the `delegation-brief-craft` slot schema, with `HERMES_BRIEF_GATE` off, warn and block modes and fail-open on validator errors.
