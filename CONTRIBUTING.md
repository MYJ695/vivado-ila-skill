# Contributing to vivado-ila-skill

Thanks for contributing. The repository is now organized around the `vivado-ila-debug` Codex skill and its helper resources.

## Development Setup

```bash
git clone https://github.com/MYJ695/vivado-ila-skill.git
cd vivado-ila-skill
python -m pip install -e ".[dev]"
```

## Main Areas

- `vivado-ila-debug/SKILL.md`: primary skill behavior
- `vivado-ila-debug/references/`: analysis guidance and troubleshooting references
- `vivado-ila-debug/scripts/`: helper Python and Tcl resources
- `tests/`: repository tests and fixtures

## Run Checks

```bash
pytest -v
ruff check .
python /path/to/skill-creator/scripts/quick_validate.py vivado-ila-debug
```

## Updating The Helper Scripts

1. Keep machine-readable output compatible with the skill:
   - `FPGA_ILA_JSON:{...}`
   - `FPGA_ILA_RESULT:/path/to/file`
   - `FPGA_ILA_CSV:/path/to/file.csv`
   - `FPGA_ILA_ERROR:message`
2. Prefer standard-library Python unless an external dependency is necessary.
3. Keep Tcl scripts under `vivado-ila-debug/scripts/tcl/`.
4. Add tests for parser changes, CSV handling changes, and CLI behavior.

## Updating The Skill

1. Keep `SKILL.md` focused on workflow, not long protocol reference material.
2. Put detailed guidance in `references/`.
3. Regenerate or edit `agents/openai.yaml` if the public UI metadata changes.
4. Validate the skill structure after substantial edits.

## Pull Requests

- Keep PRs focused.
- Include Vivado version and board context for hardware-specific behavior.
- Update README, references, or changelog when user-visible behavior changes.
