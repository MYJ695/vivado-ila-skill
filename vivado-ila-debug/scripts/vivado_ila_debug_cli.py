#!/usr/bin/env python3
"""Helper CLI for the vivado-ila-debug Codex skill."""

from __future__ import annotations

import argparse
import json
import sys

from vivado_ila_debug import __version__
from vivado_ila_debug.hw_server import check_hw_server
from vivado_ila_debug.ila import capture as capture_ila
from vivado_ila_debug.ila import connect as connect_hw
from vivado_ila_debug.ila import list_ilas as list_hw_ilas
from vivado_ila_debug.probe_discovery import find_ltx
from vivado_ila_debug.vivado import find_vivado
from vivado_ila_debug.waveform import (
    analyze_waveform,
    compare_waveforms,
    format_comparison,
    parse_csv,
    summarize,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Vivado ILA helper CLI for Codex skills.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    connect_parser = subparsers.add_parser("connect", help="Check hw_server and enumerate devices.")
    connect_parser.add_argument("--server", default="localhost:3121")
    connect_parser.add_argument("--mock-vivado-output")
    connect_parser.set_defaults(func=cmd_connect)

    list_parser = subparsers.add_parser("list-ilas", help="List ILA cores and probe names.")
    list_parser.add_argument("--server", default="localhost:3121")
    list_parser.add_argument("--project")
    list_parser.add_argument("--ltx")
    list_parser.add_argument("--mock-vivado-output")
    list_parser.set_defaults(func=cmd_list_ilas)

    capture_parser = subparsers.add_parser("capture", help="Arm an ILA, capture, and export CSV.")
    capture_parser.add_argument("--server", default="localhost:3121")
    capture_parser.add_argument("--project")
    capture_parser.add_argument("--ltx")
    capture_parser.add_argument("--ila", default="auto")
    capture_parser.add_argument("--out", default="captures/capture.csv")
    capture_parser.add_argument("--trigger", choices=["immediate", "basic"], default="immediate")
    capture_parser.add_argument("--timeout", type=int, default=30000)
    capture_parser.add_argument("--mock-vivado-output")
    capture_parser.set_defaults(func=cmd_capture)

    summarize_parser = subparsers.add_parser("summarize", help="Summarize one exported CSV capture.")
    summarize_parser.add_argument("csv_path")
    summarize_parser.set_defaults(func=cmd_summarize)

    compare_parser = subparsers.add_parser("compare", help="Compare two exported CSV captures.")
    compare_parser.add_argument("left_csv")
    compare_parser.add_argument("right_csv")
    compare_parser.set_defaults(func=cmd_compare)

    vivado_parser = subparsers.add_parser("which-vivado", help="Show the resolved Vivado executable.")
    vivado_parser.set_defaults(func=cmd_which_vivado)

    return parser


def _resolve_ltx(args: argparse.Namespace) -> str:
    if args.ltx:
        return args.ltx
    if args.project:
        return find_ltx(args.project)
    return "none"


def _check_hw_server_if_needed(args: argparse.Namespace) -> None:
    if getattr(args, "mock_vivado_output", None):
        return
    check_hw_server(args.server)


def cmd_connect(args: argparse.Namespace) -> int:
    _check_hw_server_if_needed(args)
    info = connect_hw(args.server, mock_output_path=args.mock_vivado_output)
    devices = info.get("devices", [])
    print(f"Found {len(devices)} device(s) on {args.server}:")
    for device in devices:
        print(f"  {device['name']} part={device['part']} IR_length={device['ir_length']}")
    print("FPGA_ILA_JSON:" + json.dumps(info))
    return 0


def cmd_list_ilas(args: argparse.Namespace) -> int:
    _check_hw_server_if_needed(args)
    ltx_path = "none"
    if args.ltx or args.project:
        ltx_path = _resolve_ltx(args)
        print(f"Probe file: {ltx_path}")
    info = list_hw_ilas(args.server, ltx_file=ltx_path, mock_output_path=args.mock_vivado_output)
    print(f"Device: {info.get('device', 'unknown')}")
    for ila in info.get("ilas", []):
        print(f"[{ila['name']}] depth={ila['depth']}")
        for probe in ila.get("probes", []):
            print(f"  {probe['name']} width={probe['width']}")
    print("FPGA_ILA_JSON:" + json.dumps(info))
    return 0


def cmd_capture(args: argparse.Namespace) -> int:
    _check_hw_server_if_needed(args)
    ltx_path = _resolve_ltx(args) if args.ltx or args.project else "none"
    print(f"Capturing: ila={args.ila} trigger={args.trigger} timeout_ms={args.timeout}")
    csv_path = capture_ila(
        hw_server=args.server,
        ltx_file=ltx_path,
        ila_name=args.ila,
        out_csv=args.out,
        trigger_mode=args.trigger,
        timeout_ms=args.timeout,
        mock_output_path=args.mock_vivado_output,
    )
    summary = summarize(parse_csv(csv_path))
    print("Capture complete: " + csv_path)
    print(summary)
    print("FPGA_ILA_CSV:" + csv_path)
    return 0


def cmd_summarize(args: argparse.Namespace) -> int:
    waveform = parse_csv(args.csv_path)
    analysis = analyze_waveform(waveform)
    print(summarize(waveform))
    print("FPGA_ILA_JSON:" + json.dumps(analysis))
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    left = parse_csv(args.left_csv)
    right = parse_csv(args.right_csv)
    diff = compare_waveforms(left, right)
    print(format_comparison(diff))
    print("FPGA_ILA_JSON:" + json.dumps(diff))
    return 0


def cmd_which_vivado(args: argparse.Namespace) -> int:
    del args
    print("Vivado: " + find_vivado())
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print("FPGA_ILA_ERROR:" + str(exc), file=sys.stderr)
        return 1
    except RuntimeError as exc:
        print("FPGA_ILA_ERROR:" + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
