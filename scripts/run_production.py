"""One-command local production runner for DIMAS episodes."""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    "shorts": ("", "episodes/{episode}_shots.json", "episodes/{episode}_edit.json", "1080x1920"),
    "long": ("_long", "episodes/{episode}_shots_long.json", "episodes/{episode}_edit_long.json", "1920x1080"),
}

def run(cmd, cwd=ROOT):
    print("\n+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), cwd=cwd, check=True)

def main():
    ap = argparse.ArgumentParser(description="Render a complete DIMAS episode locally")
    ap.add_argument("--episode", choices=["EP001", "EP002"], required=True)
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--blender", default=os.environ.get("BLENDER_EXECUTABLE", "blender"))
    ap.add_argument("--output-dir", default="build")
    args = ap.parse_args()
    suffix, shot_tpl, edit_tpl, _ = FORMATS[args.format]
    shots = ROOT / shot_tpl.format(episode=args.episode)
    edit = ROOT / edit_tpl.format(episode=args.episode)
    output_root = (ROOT / args.output_dir / (args.episode + suffix)).resolve()
    scene_dir = (ROOT / args.output_dir / "scene").resolve()
    render_dir = output_root / "renders"
    output_root.mkdir(parents=True, exist_ok=True)
    scene_dir.mkdir(parents=True, exist_ok=True)
    scene = scene_dir / "dimas_starter_scene.blend"
    mp4 = output_root / (args.episode + suffix + ".mp4")
    voice = output_root / "voiceover.wav"
    music = output_root / "music.wav"
    sfx = output_root / "sfx.wav"
    thumb = output_root / "thumbnail.png"

    run([args.blender, "--background", "--python", ROOT / "blender/generate_dimas_assets.py"], cwd=scene_dir)
    run([args.blender, "--background", scene, "--python", ROOT / "blender/validate_generated_scene.py"])
    run([args.blender, "--background", scene, "--python", ROOT / "blender/assemble_shots.py",
         "--", "--manifest", shots, "--validate-only"])
    run([args.blender, "--background", scene, "--python", ROOT / "blender/assemble_shots.py",
         "--", "--manifest", shots, "--output", render_dir, "--render"])
    run(["python", ROOT / "scripts/check_render_frames.py", "--manifest", shots, "--render-dir", render_dir])
    run(["python", ROOT / "scripts/generate_voiceover.py", "--manifest", edit, "--output", voice])
    run(["python", ROOT / "scripts/generate_audio_assets.py", "--manifest", edit, "--music", music, "--sfx", sfx])
    run(["python", ROOT / "scripts/assemble_episode.py", "--manifest", edit, "--render-dir", render_dir,
         "--voiceover-file", voice, "--music-file", music, "--sfx-file", sfx, "--output", mp4])
    manifest = json.loads(shots.read_text(encoding="utf-8"))
    first = manifest["shots"][0]["id"]
    run(["python", ROOT / "scripts/create_thumbnail.py", "--image",
         render_dir / first / "frame_0001.png", "--output", thumb, "--title", manifest["title"]])
    print("\nPRODUCTION_COMPLETE")
    print("MP4:", mp4)
    print("Thumbnail:", thumb)
    print("Audio assets:", voice, music, sfx)

if __name__ == "__main__":
    main()
