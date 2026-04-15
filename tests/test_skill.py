from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_MD = ROOT / "vivado-ila-debug" / "SKILL.md"


def test_skill_mentions_required_inputs() -> None:
    text = SKILL_MD.read_text(encoding="utf-8")
    assert "Vivado version" in text
    assert "Operating system" in text
    assert "`hw_server` address" in text
    assert "`.xpr` path or explicit `.ltx` path" in text
    assert "what the user expects to see" in text


def test_skill_references_helper_cli_and_docs() -> None:
    text = SKILL_MD.read_text(encoding="utf-8")
    assert "vivado_ila_debug_cli.py capture" in text
    assert "./references/analysis-axi.md" in text
    assert "./references/common-errors.md" in text
