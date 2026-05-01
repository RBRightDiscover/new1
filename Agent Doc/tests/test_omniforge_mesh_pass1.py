from agent_core.profile import OMNIFORGE_SYSTEM_PROMPT
from agent_core.reporter import build_report
from agent_core.risk import classify_risk, command_requires_approval


def test_prompt_importable():
    assert "OmniForge" in OMNIFORGE_SYSTEM_PROMPT


def test_classify_risk_high():
    assert classify_risk("please delete prod database") == "requires_approval"


def test_classify_risk_low():
    assert classify_risk("summarize this file") == "low_risk"


def test_command_requires_approval():
    assert command_requires_approval("rm", ["-rf", "/tmp/x"]) is True
    assert command_requires_approval("echo", ["hello"]) is False


def test_reporter_sections_present():
    report = build_report("a", "b", "c", "d", "e", "f", "g")
    for section in [
        "Objective:",
        "Inspected:",
        "Done:",
        "Changed:",
        "Verified:",
        "Remaining:",
        "Next Step:",
    ]:
        assert section in report
