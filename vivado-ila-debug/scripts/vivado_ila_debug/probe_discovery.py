"""Auto-discover .ltx probe files from a Vivado project directory."""

from __future__ import annotations

import glob
from pathlib import Path


def find_ltx(project_path: str) -> str:
    """Find the newest .ltx file for a Vivado project path."""
    path = Path(project_path)

    if path.is_file() and path.suffix == ".xpr":
        project_dir = path.parent
        project_name = path.stem
    elif path.is_dir():
        project_dir = path
        xprs = list(path.glob("*.xpr"))
        project_name = xprs[0].stem if xprs else path.name
    else:
        raise FileNotFoundError(f"Project path not found: {project_path}")

    preferred_groups = [
        glob.glob(str(project_dir / f"{project_name}.runs" / "impl_1" / "*.ltx")),
        glob.glob(str(project_dir / f"{project_name}.hw" / "*.ltx")),
        glob.glob(str(project_dir / f"{project_name}.runs" / "impl_*" / "*.ltx")),
    ]

    unique_groups = []
    seen = set()
    for group in preferred_groups:
        current_group = []
        for candidate in group:
            if candidate not in seen:
                current_group.append(candidate)
                seen.add(candidate)
        unique_groups.append(current_group)

    if not any(unique_groups):
        raise FileNotFoundError(
            f"No .ltx probe file found for project '{project_name}'.\n"
            f"Searched in: {project_dir}\n\n"
            "Run implementation or bitstream generation first, or pass --ltx explicitly."
        )

    for group in unique_groups:
        if group:
            group.sort(key=lambda item: Path(item).stat().st_mtime, reverse=True)
            return str(Path(group[0]).resolve())

    raise FileNotFoundError(f"No .ltx probe file found for project '{project_name}'.")
