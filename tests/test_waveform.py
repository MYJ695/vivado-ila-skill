from __future__ import annotations

from pathlib import Path

from vivado_ila_debug.ila import parse_tagged_output
from vivado_ila_debug.waveform import analyze_waveform, compare_waveforms, parse_csv


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_parse_tagged_output_extracts_json_and_result() -> None:
    raw = "\n".join(
        [
            'FPGA_ILA_JSON:{"ok": true}',
            "FPGA_ILA_INFO:Using ILA: hw_ila_1",
            "FPGA_ILA_RESULT:capture.csv",
        ]
    )
    parsed = parse_tagged_output(raw)
    assert parsed["json"] == {"ok": True}
    assert parsed["result_path"] == "capture.csv"
    assert parsed["info"] == ["Using ILA: hw_ila_1"]


def test_analyze_waveform_detects_stalls_and_constants() -> None:
    waveform = parse_csv(str(FIXTURES / "captures" / "stall_capture.csv"))
    analysis = analyze_waveform(waveform)
    assert "idle_flag" in analysis["constant_signals"]
    assert analysis["valid_ready_pairs"][0]["stall_cycles"] == 3
    assert analysis["valid_ready_pairs"][0]["longest_stall"] == 2


def test_compare_waveforms_finds_mismatch() -> None:
    left = parse_csv(str(FIXTURES / "captures" / "normal_capture.csv"))
    right = parse_csv(str(FIXTURES / "captures" / "changed_capture.csv"))
    diff = compare_waveforms(left, right)
    changed_names = [item["name"] for item in diff["changed"]]
    assert "state[1:0]" in changed_names
