import importlib.util
import json
import logging
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(__file__).parent / "fixtures" / "delegate-designer.md"

spec = importlib.util.spec_from_file_location("brief_gate", ROOT / "__init__.py")
brief_gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brief_gate)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    monkeypatch.delenv("HERMES_BRIEF_GATE", raising=False)


def astra_args():
    task = json.loads(
        (Path(__file__).parent / "fixtures" / "astra_task0.json").read_text()
    )
    return {"tasks": [task]}


def example_brief():
    text = TEMPLATE.read_text()
    section = text.split("## 4. Concrete, Copy-Pasteable Example Brief", 1)[1]
    block = section.split("```text", 1)[1].split("```", 1)[0].strip("\n")
    lines = block.splitlines()
    idx = lines.index("SCOPE")
    return {
        "profile": "designer",
        "goal": "\n".join(lines[:idx]).strip(),
        "context": "\n".join(lines[idx:]).strip(),
    }


def test_a_astra_one_line_brief_is_blocked():
    result = brief_gate.pre_tool_call("delegate_task", astra_args())
    assert result is not None
    assert result["action"] == "block"
    msg = result["message"]
    assert "task[0]" in msg
    for header in (
        "TASK",
        "FIRST ACTION",
        "OUTCOME",
        "SCOPE",
        "DECISIONS YOU CANNOT READ FROM THE REPO",
        "INPUTS",
        "CHECKS",
        "BUDGET",
        "STOP AND ASK",
        "REPORT",
        "DIALS",
        "DESIGNER ADAPTER",
    ):
        assert header in msg
    assert "delegate-designer.md" in msg
    assert "references/" in msg
    assert "delegate_task again" in msg


def test_b_template_example_passes():
    assert brief_gate.pre_tool_call(
        "delegate_task", {"tasks": [example_brief()]}
    ) is None


def test_c_non_task_calls_pass():
    assert brief_gate.pre_tool_call("delegate_task", {"action": "list"}) is None
    assert brief_gate.pre_tool_call("terminal", {"command": "ls"}) is None
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": []}) is None
    assert brief_gate.pre_tool_call("delegate_task", None) is None


def test_d_dials_missing_specificity_is_blocked():
    brief = example_brief()
    brief["context"] = brief["context"].replace("SPECIFICITY: step-level\n", "")
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "DIALS" in result["message"]
    assert "SPECIFICITY:" in result["message"]


def test_e_two_headers_on_one_line_fails_both():
    brief = example_brief()
    goal = brief["goal"].replace("TASK\n", "TASK FIRST ACTION\n", 1)
    goal = goal.replace("\nFIRST ACTION\n", "\n", 1)
    brief["goal"] = goal
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "TASK" in result["message"]
    assert "FIRST ACTION" in result["message"]


def test_f_validator_exception_returns_none(monkeypatch):
    def boom(tasks):
        raise RuntimeError("boom")

    monkeypatch.setattr(brief_gate, "_validate_tasks", boom)
    assert brief_gate.pre_tool_call(
        "delegate_task", {"tasks": [example_brief()]}
    ) is None


def test_register_registers_single_pre_tool_call_hook():
    calls = []

    class Ctx:
        def register_hook(self, name, cb):
            calls.append((name, cb))

    brief_gate.register(Ctx())
    assert calls == [("pre_tool_call", brief_gate.pre_tool_call)]


def test_missing_profile_is_reported_and_adapter_check_skipped():
    brief = example_brief()
    del brief["profile"]
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "task[0]" in result["message"]
    assert "profile" in result["message"]
    assert "DESIGNER ADAPTER" not in result["message"]


def test_non_string_profile_is_reported():
    brief = example_brief()
    brief["profile"] = 7
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "profile" in result["message"]


def test_non_dict_task_is_reported():
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": ["nope"]})
    assert result["action"] == "block"
    assert "task[0]" in result["message"]


def test_non_string_goal_and_context_are_reported():
    brief = example_brief()
    brief["goal"] = 123
    brief["context"] = None
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    msg = result["message"]
    assert "task[0]" in msg
    assert "goal" in msg
    assert "context" in msg


def test_warn_mode_logs_and_returns_none(caplog, monkeypatch):
    monkeypatch.setenv("HERMES_BRIEF_GATE", "warn")
    with caplog.at_level(logging.WARNING, logger="brief-gate"):
        assert brief_gate.pre_tool_call("delegate_task", astra_args()) is None
    assert "task[0]" in caplog.text


def test_off_mode_skips_validation(monkeypatch):
    monkeypatch.setenv("HERMES_BRIEF_GATE", "off")

    def boom(tasks):
        raise AssertionError("validator must not run in off mode")

    monkeypatch.setattr(brief_gate, "_validate_tasks", boom)
    assert brief_gate.pre_tool_call("delegate_task", astra_args()) is None


def test_unknown_mode_defaults_to_block(monkeypatch):
    monkeypatch.setenv("HERMES_BRIEF_GATE", "banana")
    result = brief_gate.pre_tool_call("delegate_task", astra_args())
    assert result["action"] == "block"


def test_all_failing_tasks_are_named_in_one_message():
    args = astra_args()
    bad = example_brief()
    bad["context"] = bad["context"].replace(
        "HARNESS: full + separate evaluator", "HARNESS_MISSING"
    )
    args["tasks"].append(bad)
    result = brief_gate.pre_tool_call("delegate_task", args)
    msg = result["message"]
    assert "task[0]" in msg
    assert "task[1]" in msg
    assert "HARNESS:" in msg


def astra_task():
    return json.loads(
        (Path(__file__).parent / "fixtures" / "astra_task0.json").read_text()
    )


def brief_with_adapter(profile, header):
    brief = example_brief()
    brief["profile"] = profile
    brief["context"] = brief["context"].replace("DESIGNER ADAPTER", header)
    return brief


def test_g_json_string_tasks_are_blocked():
    result = brief_gate.pre_tool_call(
        "delegate_task", {"tasks": json.dumps(astra_args()["tasks"])}
    )
    assert result is not None
    assert result["action"] == "block"
    assert "task[0]" in result["message"]


def test_g_json_string_of_valid_tasks_passes():
    assert (
        brief_gate.pre_tool_call(
            "delegate_task", {"tasks": json.dumps([example_brief()])}
        )
        is None
    )


@pytest.mark.parametrize("raw", ["not json", "{}", "5", "null", '"x"'])
def test_g_non_list_json_string_tasks_return_none(raw):
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": raw}) is None


def test_g_legacy_top_level_goal_is_blocked():
    task = astra_task()
    result = brief_gate.pre_tool_call(
        "delegate_task", {"goal": task["goal"], "context": task["context"]}
    )
    assert result is not None
    assert result["action"] == "block"
    msg = result["message"]
    assert "task[0]" in msg
    assert "TASK" in msg
    assert "profile" in msg


def test_g_legacy_top_level_with_profile_and_empty_tasks_is_blocked():
    task = astra_task()
    result = brief_gate.pre_tool_call(
        "delegate_task",
        {
            "profile": "designer",
            "goal": task["goal"],
            "context": task["context"],
            "tasks": [],
        },
    )
    assert result is not None
    assert result["action"] == "block"
    assert "TASK" in result["message"]


def test_g_legacy_valid_brief_passes():
    brief = example_brief()
    assert (
        brief_gate.pre_tool_call(
            "delegate_task",
            {
                "profile": brief["profile"],
                "goal": brief["goal"],
                "context": brief["context"],
            },
        )
        is None
    )


def test_g_legacy_blank_goal_passes():
    assert (
        brief_gate.pre_tool_call(
            "delegate_task", {"goal": "  \n ", "context": "anything"}
        )
        is None
    )


@pytest.mark.parametrize("action", ["list", "steer", "stop", "continue"])
def test_g_legacy_control_actions_pass(action):
    task = astra_task()
    assert (
        brief_gate.pre_tool_call(
            "delegate_task",
            {"action": action, "goal": task["goal"], "context": task["context"]},
        )
        is None
    )


def test_g_legacy_other_action_is_gated():
    task = astra_task()
    result = brief_gate.pre_tool_call(
        "delegate_task",
        {"action": "spawn", "goal": task["goal"], "context": task["context"]},
    )
    assert result is not None
    assert result["action"] == "block"


def test_h_bold_labels_pass():
    brief = example_brief()
    for label in ("In:", "Out:", "SPECIFICITY:", "HARNESS:"):
        brief["context"] = brief["context"].replace(label, f"**{label}**", 1)
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]}) is None


@pytest.mark.parametrize(
    "profile,header",
    [("my.agent", "MY.AGENT ADAPTER"), ("2fa-bot", "2FA-BOT ADAPTER")],
)
def test_i_profile_with_dot_or_leading_digit_passes(profile, header):
    brief = brief_with_adapter(profile, header)
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]}) is None


@pytest.mark.parametrize(
    "profile,header",
    [("my.agent", "MY.AGENT ADAPTER"), ("2fa-bot", "2FA-BOT ADAPTER")],
)
def test_i_profile_adapter_ends_dials_region(profile, header):
    brief = brief_with_adapter(profile, header)
    context = brief["context"].replace("SPECIFICITY: step-level\n", "")
    brief["context"] = context.replace(
        header, header + "\nSPECIFICITY: step-level"
    )
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result is not None
    assert result["action"] == "block"
    assert "SPECIFICITY:" in result["message"]


def test_j_block_message_has_single_compact_skeleton():
    msg = brief_gate.pre_tool_call("delegate_task", astra_args())["message"]
    assert msg.count("Skeleton") == 1
    skeleton = msg[msg.index("Skeleton"):]
    assert len(skeleton) < 900
    assert "<" not in skeleton
    assert ">" not in skeleton
    assert "ENGINEER ADAPTER (the profile name in caps)" in skeleton
    lines = skeleton.splitlines()
    for header in (
        "TASK",
        "FIRST ACTION",
        "OUTCOME",
        "SCOPE",
        "In:",
        "Out:",
        "DECISIONS YOU CANNOT READ FROM THE REPO",
        "INPUTS",
        "CHECKS",
        "BUDGET",
        "STOP AND ASK",
        "REPORT",
        "DIALS",
        "SPECIFICITY:",
        "HARNESS:",
    ):
        assert header in lines


def test_k_skill_has_goal_versus_context_split_section():
    skill = Path(__file__).parent / "fixtures" / "delegation-brief-craft.md"
    text = skill.read_text(encoding="utf-8")
    assert "## Goal versus context split" in text
    section = text.split("## Goal versus context split", 1)[1].split("\n## ", 1)[0]
    lines = [line for line in section.splitlines() if line.strip()]
    assert len(lines) <= 8
    assert "goal" in section.lower()
    assert "context" in section.lower()
    assert "TASK" in section
    assert "SCOPE" in section


def lite_brief():
    return {
        "profile": "engineer",
        "goal": "TASK\nfind the slow test\nOUTCOME\nlist of slow tests",
        "context": (
            "MODE: read-only\n"
            "INPUTS\ntests/\n"
            "CHECKS\npytest --durations=10\n"
            "REPORT\nslowest tests"
        ),
    }


def test_l_lite_brief_passes():
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": [lite_brief()]}) is None


def test_l_bold_mode_line_triggers_lite():
    brief = lite_brief()
    brief["context"] = brief["context"].replace("MODE: read-only", "**MODE: read-only**")
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]}) is None


def test_l_lite_brief_with_full_headers_also_passes():
    brief = example_brief()
    brief["context"] = "MODE: read-only\n" + brief["context"]
    assert brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]}) is None


@pytest.mark.parametrize(
    "missing,section",
    [
        ("TASK", "goal"),
        ("OUTCOME", "goal"),
        ("INPUTS", "context"),
        ("CHECKS", "context"),
        ("REPORT", "context"),
    ],
)
def test_l_lite_missing_each_required_header_is_blocked(missing, section):
    brief = lite_brief()
    lines = brief[section].splitlines()
    idx = lines.index(missing)
    end = idx + 1
    while end < len(lines) and lines[end] not in (
        "TASK", "OUTCOME", "INPUTS", "CHECKS", "REPORT", "MODE: read-only",
    ):
        end += 1
    brief[section] = "\n".join(lines[:idx] + lines[end:])
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    msg = result["message"]
    assert missing in msg
    assert "MODE: read-only" in msg


def test_l_mode_line_in_goal_does_not_trigger_lite():
    brief = lite_brief()
    brief["goal"] = "MODE: read-only\n" + brief["goal"]
    brief["context"] = brief["context"].replace("MODE: read-only\n", "")
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "SCOPE" in result["message"]


def test_l_inline_mode_line_does_not_trigger_lite():
    brief = lite_brief()
    brief["context"] = brief["context"].replace(
        "MODE: read-only", "MODE: read-only foo"
    )
    result = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})
    assert result["action"] == "block"
    assert "SCOPE" in result["message"]


def test_l_full_brief_message_still_uses_full_skeleton():
    msg = brief_gate.pre_tool_call("delegate_task", astra_args())["message"]
    assert "DIALS" in msg
    assert "MODE: read-only" not in msg


def test_l_lite_block_message_has_short_skeleton():
    brief = lite_brief()
    brief["context"] = brief["context"].replace("CHECK" + "S\n", "")
    msg = brief_gate.pre_tool_call("delegate_task", {"tasks": [brief]})["message"]
    assert "CHECKS" in msg
    assert "DIALS" not in msg
    skeleton = msg[msg.lower().index("skeleton"):]
    assert len(skeleton) < 400
    assert "<" not in skeleton
    assert ">" not in skeleton
    assert "MODE: read-only" in skeleton
    lines = skeleton.splitlines()
    for header in ("TASK", "OUTCOME", "INPUTS", "CHECKS", "REPORT"):
        assert header in lines


def test_l_mixed_message_prints_both_skeletons_once():
    good_full_fail = example_brief()
    good_full_fail["context"] = good_full_fail["context"].replace(
        "SPECIFICITY: step-level\n", ""
    )
    lite_fail = lite_brief()
    lite_fail["context"] = lite_fail["context"].replace("REPORT\nslowest tests", "")
    args = {"tasks": [good_full_fail, lite_fail]}
    msg = brief_gate.pre_tool_call("delegate_task", args)["message"]
    assert msg.count("Skeleton") == 2
    assert "ENGINEER ADAPTER" in msg
    assert "MODE: read-only" in msg
