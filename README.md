# hermes-brief-gate

A Hermes plugin that checks every `delegate_task` call before a child agent starts.

The gate looks at each task brief for the slot headers from `delegation-brief-craft`
(`TASK`, `FIRST ACTION`, `OUTCOME`, then `SCOPE`, `INPUTS`, `CHECKS`, and the rest).
If a brief fails, the hook returns a block directive. The block message is the tool
result, so the child is never spawned. If a brief passes, the hook returns `None` and
the call continues. The plugin fails open on its own errors: a bug in the validator
never stops all delegation.

Only the shape of a brief is checked, not its content. It registers one hook,
`pre_tool_call`, and no tools.

A brief whose `context` has the line `MODE: read-only` uses the lite form: only `TASK` and `OUTCOME` in `goal`, and `INPUTS`, `CHECKS` and `REPORT` in `context`. Lite is only for tasks that change no files outside scratch.

## Install

Enable `brief-gate` in your Hermes `config.yaml` under `plugins.enabled`.

Clone into your plugins directory:

```sh
git clone git@github.com:AayanShabbir/hermes-brief-gate.git \
  ~/.hermes/plugins/brief-gate
```

If you already keep a checkout elsewhere, symlink it instead:

```sh
ln -s /path/to/hermes-brief-gate ~/.hermes/plugins/brief-gate
```

## Switch

`HERMES_BRIEF_GATE` is read on every call. Values are trimmed and lower-cased.

| Value | Behaviour |
|---|---|
| unset | `block` (default) |
| `off` | gate skipped, call continues |
| `warn` | problem is logged at warning level, call continues |
| anything else (including `""` and `garbage`) | treated as `block` |

## Tests

Tests are stdlib-only plus `pytest`, and use fixtures under `tests/fixtures/`.
They do not load Hermes internals, so the GitHub Actions workflow runs them on
every push to `main`.

```sh
python3 -m pytest tests -q
```

## Licence

Licensing is undecided. No licence file is included.
