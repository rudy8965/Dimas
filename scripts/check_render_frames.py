"""Fail fast when a rendered shot is missing, wrongly sized, or visually blank."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageStat

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--render-dir", required=True)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    render_root = Path(args.render_dir)
    if not render_root.is_absolute():
        render_root = Path.cwd() / render_root
    short = manifest["shots"][0]["aspect_ratio"] == "9:16"
    expected = (540, 960) if args.preview and short else (960, 540) if args.preview else (1080, 1920) if short else (1920, 1080)
    total = 0
    errors = []
    for shot in manifest["shots"]:
        frame_dir = render_root / shot["id"]
        frames = sorted(frame_dir.glob("frame_*.png"))
        expected_count = 1 if args.preview else int(round(float(shot["duration_seconds"]) * int(manifest.get("fps", 24))))
        if len(frames) != expected_count:
            errors.append(f"{shot['id']}: expected {expected_count} frames, found {len(frames)}")
            continue
        for frame in frames:
            try:
                with Image.open(frame) as image:
                    rgb = image.convert("RGB")
                    if rgb.size != expected:
                        errors.append(f"{frame}: expected {expected}, found {rgb.size}")
                        continue
                    spread = sum(ImageStat.Stat(rgb).stddev) / 3.0
                    if spread < 2.0:
                        errors.append(f"{frame}: near-uniform/blank image (channel stddev {spread:.2f})")
                    total += 1
            except Exception as exc:
                errors.append(f"{frame}: cannot read image ({exc})")
    if errors:
        for error in errors:
            print("RENDER_CHECK_FAILED:", error)
        raise SystemExit(1)
    print(f"RENDER_CHECK_OK: {total} frames across {len(manifest['shots'])} shots; dimensions {expected}")

if __name__ == "__main__":
    main()
