"""Vivado ILA CSV parsing, summary, and comparison helpers."""

from __future__ import annotations

import csv
from itertools import zip_longest
from pathlib import Path
from typing import Dict, List, Optional


def parse_csv(csv_path: str) -> dict:
    """Parse a Vivado ILA CSV export."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))

    if len(rows) < 3:
        raise ValueError(f"CSV too short ({len(rows)} rows): {csv_path}")

    header_row = rows[0]
    radix_row = rows[1]
    data_rows = rows[2:]

    signal_names = header_row[2:]
    signal_radix = radix_row[2:] if len(radix_row) > 2 else [""] * len(signal_names)
    signals = []
    for index, name in enumerate(signal_names):
        stripped = name.strip()
        if not stripped:
            continue
        signals.append(
            {
                "name": stripped,
                "radix": signal_radix[index].strip() if index < len(signal_radix) else "",
                "values": [],
            }
        )

    sample_labels: List[str] = []
    trigger_sample: Optional[int] = None

    for sample_index, row in enumerate(data_rows):
        if len(row) < 2:
            continue
        sample_labels.append(row[0].strip())
        if row[1].strip() == "1" and trigger_sample is None:
            trigger_sample = sample_index
        for signal_index, signal in enumerate(signals):
            column = signal_index + 2
            value = row[column].strip() if column < len(row) else ""
            signal["values"].append(value)

    return {
        "sample_count": len(sample_labels),
        "sample_labels": sample_labels,
        "trigger_sample": trigger_sample,
        "signals": signals,
    }


def _dedupe(values: List[str]) -> List[str]:
    return list(dict.fromkeys(values))


def _count_transitions(values: List[str]) -> int:
    if not values:
        return 0
    transitions = 0
    previous = values[0]
    for value in values[1:]:
        if value != previous:
            transitions += 1
            previous = value
    return transitions


def _infer_width(name: str) -> int:
    if "[" not in name or "]" not in name:
        return 1
    slice_text = name.split("[", 1)[1].split("]", 1)[0]
    if ":" not in slice_text:
        return 1
    upper, lower = slice_text.split(":", 1)
    if upper.isdigit() and lower.isdigit():
        return abs(int(upper) - int(lower)) + 1
    return 1


def _value_to_int(value: str, radix: str) -> Optional[int]:
    cleaned = value.strip()
    if cleaned == "":
        return None
    if any(ch in cleaned.upper() for ch in ("X", "Z")):
        return None

    normalized = radix.lower()
    try:
        if normalized == "binary":
            return int(cleaned, 2)
        if normalized in ("unsigned", "signed", "decimal"):
            return int(cleaned, 10)
        return int(cleaned, 16)
    except ValueError:
        return None


def _is_asserted(value: str, radix: str) -> bool:
    as_int = _value_to_int(value, radix)
    if as_int is not None:
        return as_int != 0
    return value.strip().lower() in {"1", "true", "high"}


def _signal_index(waveform: dict) -> Dict[str, dict]:
    return {signal["name"]: signal for signal in waveform["signals"]}


def _find_valid_ready_pairs(waveform: dict) -> List[dict]:
    index = _signal_index(waveform)
    pairs = []
    seen = set()

    for signal in waveform["signals"]:
        name = signal["name"]
        lower = name.lower()
        if not lower.endswith("valid"):
            continue
        ready_name = name[:-5] + "ready"
        if ready_name not in index:
            continue
        pair_key = (name, ready_name)
        if pair_key in seen:
            continue
        seen.add(pair_key)

        valid_signal = signal
        ready_signal = index[ready_name]
        total_stalls = 0
        longest_stall = 0
        current_stall = 0

        for valid_value, ready_value in zip(valid_signal["values"], ready_signal["values"]):
            if _is_asserted(valid_value, valid_signal["radix"]) and not _is_asserted(
                ready_value, ready_signal["radix"]
            ):
                total_stalls += 1
                current_stall += 1
                longest_stall = max(longest_stall, current_stall)
            else:
                current_stall = 0

        pairs.append(
            {
                "valid": name,
                "ready": ready_name,
                "stall_cycles": total_stalls,
                "longest_stall": longest_stall,
            }
        )

    return pairs


def analyze_waveform(waveform: dict) -> dict:
    """Build a structured analysis summary for one capture."""
    signal_overview = []
    constant_signals = []
    for signal in waveform["signals"]:
        unique_values = _dedupe(signal["values"])
        transitions = _count_transitions(signal["values"])
        overview = {
            "name": signal["name"],
            "radix": signal["radix"],
            "width": _infer_width(signal["name"]),
            "constant": len(unique_values) == 1,
            "unique_count": len(unique_values),
            "transitions": transitions,
            "preview_values": unique_values[:5],
        }
        signal_overview.append(overview)
        if overview["constant"]:
            constant_signals.append(signal["name"])

    trigger_context = {}
    trigger_index = waveform.get("trigger_sample")
    if trigger_index is not None:
        for signal in waveform["signals"]:
            if trigger_index < len(signal["values"]):
                trigger_context[signal["name"]] = signal["values"][trigger_index]

    return {
        "sample_count": waveform["sample_count"],
        "trigger_sample": waveform["trigger_sample"],
        "signal_count": len(waveform["signals"]),
        "constant_signals": constant_signals,
        "signal_overview": signal_overview,
        "valid_ready_pairs": _find_valid_ready_pairs(waveform),
        "trigger_context": trigger_context,
    }


def summarize(waveform: dict) -> str:
    """Render a compact text summary for one waveform."""
    analysis = analyze_waveform(waveform)
    lines = [
        f"Samples: {analysis['sample_count']}",
        f"Trigger at sample: {analysis['trigger_sample'] if analysis['trigger_sample'] is not None else 'N/A'}",
        f"Signals: {analysis['signal_count']}",
    ]

    if analysis["constant_signals"]:
        lines.append("Constant signals: " + ", ".join(analysis["constant_signals"]))
    else:
        lines.append("Constant signals: none")

    if analysis["valid_ready_pairs"]:
        lines.append("VALID/READY pairs:")
        for pair in analysis["valid_ready_pairs"]:
            lines.append(
                f"  {pair['valid']} vs {pair['ready']}: stalls={pair['stall_cycles']}, longest={pair['longest_stall']}"
            )

    lines.append("Signal overview:")
    for overview in analysis["signal_overview"]:
        preview = ", ".join(overview["preview_values"])
        lines.append(
            f"  {overview['name']} width={overview['width']} transitions={overview['transitions']} preview=[{preview}]"
        )
    return "\n".join(lines)


def compare_waveforms(left: dict, right: dict) -> dict:
    """Compare two waveform dictionaries by signal name."""
    left_index = _signal_index(left)
    right_index = _signal_index(right)

    common_signals = sorted(set(left_index) & set(right_index))
    only_left = sorted(set(left_index) - set(right_index))
    only_right = sorted(set(right_index) - set(left_index))
    changed = []
    unchanged = []

    for name in common_signals:
        left_values = left_index[name]["values"]
        right_values = right_index[name]["values"]
        first_mismatch = None
        for index, (left_value, right_value) in enumerate(
            zip_longest(left_values, right_values, fillvalue="<missing>")
        ):
            if left_value != right_value:
                first_mismatch = index
                changed.append(
                    {
                        "name": name,
                        "first_mismatch": index,
                        "left": left_value,
                        "right": right_value,
                    }
                )
                break
        if first_mismatch is None:
            unchanged.append(name)

    return {
        "left_sample_count": left["sample_count"],
        "right_sample_count": right["sample_count"],
        "common_signals": common_signals,
        "only_left": only_left,
        "only_right": only_right,
        "changed": changed,
        "unchanged": unchanged,
    }


def format_comparison(diff: dict) -> str:
    """Render a human-readable comparison summary."""
    lines = [
        f"Left samples: {diff['left_sample_count']}",
        f"Right samples: {diff['right_sample_count']}",
        f"Common signals: {len(diff['common_signals'])}",
    ]
    if diff["only_left"]:
        lines.append("Only in left: " + ", ".join(diff["only_left"]))
    if diff["only_right"]:
        lines.append("Only in right: " + ", ".join(diff["only_right"]))

    if diff["changed"]:
        lines.append("Changed signals:")
        for item in diff["changed"]:
            lines.append(
                f"  {item['name']}: first mismatch at sample {item['first_mismatch']} ({item['left']} != {item['right']})"
            )
    else:
        lines.append("Changed signals: none")
    return "\n".join(lines)
