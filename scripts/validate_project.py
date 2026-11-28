#!/usr/bin/env python3
"""Validate DIMAS repository structure and episode production manifests."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "docs/CHARACTER_BIBLE.md",
    "docs/WORLD_BIBLE.md",
    "docs/CONTINUITY_RULES.md",
    "docs/PRODUCTION_PIPELINE.md",
    "prompts/MASTER_VISUAL_PROMPT.md",
    "episodes/EPISODE_TEMPLATE.md",
    "assets/ASSET_STATUS.md",
    "config/production.example.env",
    "scripts/assemble_episode.py",
    "scripts/create_thumbnail.py",
    ".github/workflows/render-episode.yml",
]
errors = [f"Missing required file: {name}" for name in REQUIRED if not (ROOT / name).is_file()]
if "DIMAS" not in (ROOT / "README.md").read_text(encoding="utf-8"):
    errors.append("README must identify project as DIMAS.")

SUPPORTED_CHARACTERS = {"dimas", "raka", "ibu_sri", "bu_tini", "budi", "dina", "pak_joko"}
SUPPORTED_DIMAS_ACTIONS = {
    "DIMAS_WALK_BLOCKOUT", "DIMAS_RUN_BLOCKOUT", "DIMAS_IDLE_BREATHING",
    "DIMAS_JUMP_BLOCKOUT", "DIMAS_SEARCH_BLOCKOUT", "DIMAS_APOLOGIZE_BLOCKOUT",
}
SUPPORTED_ACTIONS = SUPPORTED_DIMAS_ACTIONS | {
    "RAKA_IDLE_BREATHING", "RAKA_WALK_BLOCKOUT", "RAKA_REACT_BLOCKOUT",
    "IBU_SRI_IDLE_BREATHING", "IBU_SRI_WALK_BLOCKOUT", "IBU_SRI_TALK_BLOCKOUT",
    "BU_TINI_IDLE_BREATHING", "BU_TINI_WALK_BLOCKOUT", "BU_TINI_TALK_BLOCKOUT",
    "BUDI_IDLE_BREATHING", "BUDI_WALK_BLOCKOUT", "BUDI_TALK_BLOCKOUT",
    "DINA_IDLE_BREATHING", "DINA_WALK_BLOCKOUT", "DINA_TALK_BLOCKOUT",
    "PAK_JOKO_IDLE_BREATHING", "PAK_JOKO_WALK_BLOCKOUT", "PAK_JOKO_TALK_BLOCKOUT",
}
PROPS = {
    "EP002_SchoolBag_Main", "EP002_SchoolBag_FrontPocket", "EP002_SchoolBag_TopFlap",
    "EP002_Wallet_Body", "EP002_Wallet_Fold", "EP002_Banknote_00",
    "EP002_Banknote_01", "EP002_Banknote_02", "EP002_SchoolBook_00",
    "EP002_SchoolBook_01", "EP002_SchoolBook_02", "EP002_SmallToy_Ball",
    "EP001_Phone_Body", "EP001_Phone_Screen", "EP001_Sock_Left",
    "EP001_Sock_Right", "EP001_Folded_Uniform", "EP001_Bread",
    "EP001_Water_Bottle", "EP001_School_Bag",
}

for episode in ("EP001", "EP002"):
    for suffix in ("", "_long"):
        shot_path = ROOT / "episodes" / f"{episode}_shots{suffix}.json"
        edit_path = ROOT / "episodes" / f"{episode}_edit{suffix}.json"
        if not shot_path.is_file() or not edit_path.is_file():
            errors.append(f"Missing shot/edit manifest pair: {episode}{suffix}")
            continue
        try:
            shot_data = json.loads(shot_path.read_text(encoding="utf-8"))
            edit_data = json.loads(edit_path.read_text(encoding="utf-8"))
            shot_list = shot_data["shots"]
            edit_list = edit_data["shots"]
            shot_ids = [shot["id"] for shot in shot_list]
            edit_ids = [shot["id"] for shot in edit_list]
            if shot_ids != edit_ids:
                errors.append(f"{episode}{suffix}: shot/edit IDs or ordering differ")
            if shot_data.get("episode_id") != episode or edit_data.get("episode_id") != episode:
                errors.append(f"{episode}{suffix}: episode_id mismatch")
            if shot_data.get("fps") != edit_data.get("fps"):
                errors.append(f"{episode}{suffix}: FPS mismatch")
            for shot, edit in zip(shot_list, edit_list):
                if abs(float(shot["duration_seconds"]) - float(edit["duration_seconds"])) > 0.001:
                    errors.append(f"{episode}{suffix}/{shot['id']}: duration mismatch")
                characters = set(shot.get("characters", []))
                unknown = characters - SUPPORTED_CHARACTERS
                if unknown:
                    errors.append(f"{episode}{suffix}/{shot['id']}: unsupported characters {sorted(unknown)}")
                actions = dict(shot.get("character_actions", {}))
                actions["dimas"] = shot.get("action")
                for character, action in actions.items():
                    if character in characters and action not in SUPPORTED_ACTIONS:
                        errors.append(f"{episode}{suffix}/{shot['id']}: unsupported action {action}")
                unknown_props = set(shot.get("props", [])) - PROPS
                if unknown_props:
                    errors.append(f"{episode}{suffix}/{shot['id']}: unknown props {sorted(unknown_props)}")
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f"Invalid manifest {episode}{suffix}: {exc}")

if errors:
    print("DIMAS PROJECT VALIDATION FAILED")
    print("\n".join("- " + error for error in errors))
    sys.exit(1)

print(f"Validation passed: {len(REQUIRED)} required files and 8 episode manifests checked.")
