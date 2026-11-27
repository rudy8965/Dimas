#!/usr/bin/env python3
"""Validate the DIMAS repository skeleton; this does not render media."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
required = [
    "README.md",
    "docs/CHARACTER_BIBLE.md",
    "docs/WORLD_BIBLE.md",
    "docs/CONTINUITY_RULES.md",
    "docs/PRODUCTION_PIPELINE.md",
    "prompts/MASTER_VISUAL_PROMPT.md",
    "episodes/EPISODE_TEMPLATE.md",
    "assets/ASSET_STATUS.md",
    "config/production.example.env",
]
missing = [name for name in required if not (root / name).is_file()]
if missing:
    print("Missing required files:")
    print("\n".join(f"- {name}" for name in missing))
    sys.exit(1)
if "DIMAS" not in (root / "README.md").read_text(encoding="utf-8"):
    raise SystemExit("README must identify project as DIMAS.")
print(f"Validation passed: {len(required)} required files found.")
