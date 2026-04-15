from __future__ import annotations

from pathlib import Path

from vivado_ila_debug.probe_discovery import find_ltx


def test_find_ltx_prefers_impl_1(tmp_path: Path) -> None:
    project_dir = tmp_path / "demo"
    project_dir.mkdir()
    (project_dir / "demo.xpr").write_text("", encoding="utf-8")

    impl_dir = project_dir / "demo.runs" / "impl_1"
    impl_dir.mkdir(parents=True)
    older = impl_dir / "older.ltx"
    older.write_text("impl", encoding="utf-8")

    hw_dir = project_dir / "demo.hw"
    hw_dir.mkdir()
    newer = hw_dir / "newer.ltx"
    newer.write_text("hw", encoding="utf-8")

    found = find_ltx(str(project_dir / "demo.xpr"))
    assert found.endswith("older.ltx")


def test_find_ltx_raises_when_missing(tmp_path: Path) -> None:
    project_dir = tmp_path / "empty"
    project_dir.mkdir()
    (project_dir / "empty.xpr").write_text("", encoding="utf-8")

    try:
        find_ltx(str(project_dir / "empty.xpr"))
    except FileNotFoundError as exc:
        assert "No .ltx probe file found" in str(exc)
    else:
        raise AssertionError("Expected FileNotFoundError")
