# hermes-brief-gate

A Hermes plugin that blocks `delegate_task` calls whose briefs do not follow the `delegation-brief-craft` slot schema. Hermes passes each task's `goal` and `context` to the child verbatim, so a one-line brief never reaches the subagent in the slot layout the skill expects. This hook checks the shape before the child starts and returns the block message as the tool result.

It registers one hook, `pre_tool_call`, and no tools. It checks the shape of a brief, not the quality of its content. It fails open: if the validator itself crashes, the error is logged and the call continues.

## Install

Clone or symlink the repo into your Hermes plugins directory:

```sh
git clone git@github.com:AayanShabbir/hermes-brief-gate.git \
  ~/.hermes/plugins/brief-gate
# or, from an existing checkout:
ln -s /path/to/hermes-brief-gate ~/.hermes/plugins/brief-gate
```

Then add it to `plugins.enabled` in your Hermes `config.yaml`:

```yaml
plugins:
  enabled:
    - brief-gate
```

## Brief forms

Each header must be alone on its line. `goal` holds `TASK`, `FIRST ACTION` and `OUTCOME`. `context` holds `SCOPE` (with `In:` and `Out:`), `DECISIONS YOU CANNOT READ FROM THE REPO`, `INPUTS`, `CHECKS`, `BUDGET`, `STOP AND ASK`, `REPORT`, `DIALS` (with `SPECIFICITY:` and `HARNESS:`), and the profile adapter header (`ENGINEER ADAPTER` for `profile: engineer`).

Minimal passing full brief:

```json
{
  "profile": "engineer",
  "goal": "TASK\nAdd one retry to fetch_page\nFIRST ACTION\nRead src/fetch.py\nOUTCOME\nA test showing one retry on timeout",
  "context": "SCOPE\nIn: src/fetch.py\nOut: other modules\nDECISIONS YOU CANNOT READ FROM THE REPO\nRetry once after one second\nINPUTS\nsrc/fetch.py\nCHECKS\npython -m pytest tests/test_fetch.py -q\nBUDGET\n5 tool calls\nSTOP AND ASK\nIf the retry policy is unclear\nREPORT\nDiff and test output\nDIALS\nSPECIFICITY: goal-level\nHARNESS: full\nENGINEER ADAPTER"
}
```

Lite form, for read-only tasks that write nothing outside scratch: put `MODE: read-only` alone on a line in `context`. Only `TASK` and `OUTCOME` are required in `goal`, and only `INPUTS`, `CHECKS` and `REPORT` in `context`.

```json
{
  "profile": "engineer",
  "goal": "TASK\nFind the slowest test\nOUTCOME\nList of slow tests",
  "context": "MODE: read-only\nINPUTS\ntests/\nCHECKS\npython -m pytest --durations=10 -q\nREPORT\nSlowest tests"
}
```

## Switch

`HERMES_BRIEF_GATE` is read on every call. Values are trimmed and lower-cased.

| Value | Behaviour |
|---|---|
| unset | `block` (default) |
| `off` | gate skipped, call continues |
| `warn` | problem is logged at warning level, call continues |
| anything else (including `""` and `garbage`) | treated as `block` |

## Call shapes

Gated:

- `delegate_task` with `tasks` as a list, or as a JSON string that decodes to a list.
- A legacy top-level brief with a non-blank `goal` (plus `profile` and `context`), unless `action` is one of the control actions below.

Skipped:

- Any other tool.
- Calls with `action` `list`, `steer`, `stop` or `continue` and no `tasks` list.
- Calls with no brief: empty `tasks`, unreadable JSON in `tasks`, or a blank goal.

## Known limits

- Format, not content: the gate checks headers and labels, not whether the text is good.
- `MODE: read-only` is self-declared. The gate cannot prove a lite task writes nothing.
- A later `pre_tool_call` plugin that returns `modify` can change a brief after this hook runs.
- Fail-open on crash: a validator error is logged and the delegation is allowed.

## Tests

```sh
python3 -m pytest tests -q
```

Tests use the standard library plus `pytest`, no Hermes internals, and fixtures under `tests/fixtures/`. CI runs them on Python 3.9 and 3.12 and runs `python -m compileall -q .`.

## Licence

Licensing is undecided. No licence file is included.
