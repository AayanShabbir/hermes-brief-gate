"""Block delegate_task calls whose briefs do not follow delegation-brief-craft.

Hermes passes each task's goal/context to the child verbatim, so a brief written as
one-line strings never reaches the subagent as the slot schema.
"""
from __future__ import annotations

import json
import logging
import os
import re

logger = logging.getLogger("brief-gate")

GOAL_HEADERS = ("TASK", "FIRST ACTION", "OUTCOME")
CONTEXT_HEADERS = (
    "SCOPE",
    "DECISIONS YOU CANNOT READ FROM THE REPO",
    "INPUTS",
    "CHECKS",
    "BUDGET",
    "STOP AND ASK",
    "REPORT",
    "DIALS",
)
_LITE_MODE_LINE = "MODE: read-only"
_LITE_GOAL_HEADERS = ("TASK", "OUTCOME")
_LITE_CONTEXT_HEADERS = ("INPUTS", "CHECKS", "REPORT")
_KNOWN_HEADERS = frozenset(GOAL_HEADERS + CONTEXT_HEADERS)
_ADAPTER_RE = re.compile(r"^[A-Z0-9._-][A-Z0-9._ -]* ADAPTER$")
_TEMPLATE = os.path.expanduser(
    "~/.hermes/skills/autonomous-ai-agents/"
    "delegation-brief-craft/references/delegate-designer.md"
)
_SKELETON = (
    "\nSkeleton (goal, then context; each header alone on its line):\n"
    "goal:\n"
    "TASK\n"
    "FIRST ACTION\n"
    "OUTCOME\n"
    "context:\n"
    "SCOPE\n"
    "In:\n"
    "Out:\n"
    "DECISIONS YOU CANNOT READ FROM THE REPO\n"
    "INPUTS\n"
    "CHECKS\n"
    "BUDGET\n"
    "STOP AND ASK\n"
    "REPORT\n"
    "DIALS\n"
    "SPECIFICITY:\n"
    "HARNESS:\n"
    "ENGINEER ADAPTER (the profile name in caps)"
)
_LITE_SKELETON = (
    "\nSkeleton (lite: goal, then context; each header alone on its line):\n"
    "goal:\n"
    "TASK\n"
    "OUTCOME\n"
    "context:\n"
    "MODE: read-only\n"
    "INPUTS\n"
    "CHECKS\n"
    "REPORT"
)


def _header_name(line: str) -> str:
    s = line.strip().lstrip("#").strip()
    if s.endswith(":"):
        s = s[:-1].strip()
    for mark in ("**", "__"):
        if len(s) > 2 * len(mark) and s.startswith(mark) and s.endswith(mark):
            s = s[len(mark):-len(mark)].strip()
            break
    if s.endswith(":"):
        s = s[:-1].strip()
    return s


def _is_known_header(name: str) -> bool:
    return name in _KNOWN_HEADERS or bool(_ADAPTER_RE.match(name))


def _regions(lines: list[str]) -> dict[str, tuple[int, int]]:
    hits: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        name = _header_name(line)
        if _is_known_header(name):
            hits.append((index, name))
    regions: dict[str, tuple[int, int]] = {}
    for pos, (index, name) in enumerate(hits):
        end = hits[pos + 1][0] if pos + 1 < len(hits) else len(lines)
        regions.setdefault(name, (index, end))
    return regions


def _label_text(line: str) -> str:
    s = line.strip()
    if s[:1] in ("-", "*") and not s.startswith("**"):
        s = s[1:].strip()
    if s.startswith("**"):
        s = s[2:].strip()
    if s.endswith("**"):
        s = s[:-2].strip()
    return s


def _has_label(lines: list[str], label: str) -> bool:
    return any(_label_text(line).startswith(label) for line in lines)


def _is_lite(context: str) -> bool:
    return any(_label_text(line) == _LITE_MODE_LINE for line in context.splitlines())


def _check_brief(
    label: str,
    text: str,
    required: tuple[str, ...],
    region_rules: tuple[tuple[str, tuple[str, ...]], ...],
) -> list[str]:
    lines = text.splitlines()
    regions = _regions(lines)
    problems: list[str] = []
    missing = [name for name in required if name not in regions]
    if missing:
        problems.append(f"{label}: missing header(s): " + ", ".join(missing))
    for header, labels in region_rules:
        if header not in regions:
            continue
        start, end = regions[header]
        body = lines[start + 1:end]
        for item in labels:
            if not _has_label(body, item):
                problems.append(f"{label}: {header} region missing label {item}")
    return problems


def _validate_tasks(tasks: list) -> str | None:
    failures: list[str] = []
    failing_lite: list[bool] = []
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            failures.append(f"task[{index}]: not an object")
            failing_lite.append(False)
            continue
        problems: list[str] = []
        profile = task.get("profile")
        if not isinstance(profile, str) or not profile.strip():
            problems.append("profile: missing or not a non-empty string")
            adapter = None
        else:
            adapter = f"{profile.strip().upper()} ADAPTER"
        context = task.get("context")
        lite = isinstance(context, str) and _is_lite(context)
        goal = task.get("goal")
        if not isinstance(goal, str) or not goal.strip():
            problems.append("goal: missing or not a non-empty string")
        else:
            goal_headers = _LITE_GOAL_HEADERS if lite else GOAL_HEADERS
            problems.extend(_check_brief("goal", goal, goal_headers, ()))
        if not isinstance(context, str) or not context.strip():
            problems.append("context: missing or not a non-empty string")
        elif lite:
            problems.extend(
                _check_brief("context", context, _LITE_CONTEXT_HEADERS, ())
            )
        else:
            required = CONTEXT_HEADERS + ((adapter,) if adapter else ())
            problems.extend(
                _check_brief(
                    "context",
                    context,
                    required,
                    (("SCOPE", ("In:", "Out:")), ("DIALS", ("SPECIFICITY:", "HARNESS:"))),
                )
            )
        if problems:
            failures.append(f"task[{index}]: " + "; ".join(problems))
            failing_lite.append(lite)
    if not failures:
        return None
    if all(failing_lite):
        skeletons = _LITE_SKELETON
    elif any(failing_lite):
        skeletons = _SKELETON + _LITE_SKELETON
    else:
        skeletons = _SKELETON
    return (
        "brief-gate blocked delegate_task: brief does not follow the delegation-brief-craft schema.\n"
        + "\n".join(failures)
        + f"\nTemplate: {_TEMPLATE} (other profiles: the matching template in the same references/ directory).\n"
        + "Rewrite each failing brief in this schema, then call delegate_task again."
        + skeletons
    )


def _gate_tasks(args: dict) -> list | None:
    tasks = args.get("tasks")
    if isinstance(tasks, str):
        try:
            tasks = json.loads(tasks)
        except ValueError:
            return None
        if not isinstance(tasks, list):
            return None
    if isinstance(tasks, list) and tasks:
        return tasks
    if args.get("action") in ("list", "steer", "stop", "continue"):
        return None
    goal = args.get("goal")
    if isinstance(goal, str) and goal.strip():
        return [
            {
                "profile": args.get("profile"),
                "goal": goal,
                "context": args.get("context"),
            }
        ]
    return None


# A modify directive from another plugin after this hook can still change a brief.
def pre_tool_call(tool_name=None, args=None, **kwargs):
    if tool_name != "delegate_task" or not isinstance(args, dict):
        return None
    mode = os.environ.get("HERMES_BRIEF_GATE", "block").strip().lower()
    if mode == "off":
        return None
    try:
        tasks = _gate_tasks(args)
        if not tasks:
            return None
        message = _validate_tasks(tasks)
    except Exception:
        logger.exception("brief-gate validator errored; allowing delegate_task")
        return None
    if not message:
        return None
    if mode == "warn":
        logger.warning("%s", message)
        return None
    return {"action": "block", "message": message}


def register(ctx) -> None:
    ctx.register_hook("pre_tool_call", pre_tool_call)
