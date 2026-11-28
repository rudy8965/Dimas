"""Assemble a complete episode from rendered PNG sequences into an H.264 MP4.

Requires FFmpeg with libass subtitles. Audio is optional; voiceover and music
paths in the edit manifest are relative to the repository root.
"""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path


def run(command):
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run(command, check=True)


def ffmpeg_filter_path(path):
    value = str(Path(path).resolve()).replace("\\", "\\\\")
    return value.replace(":", "\\:").replace("'", "\\'")


def srt_time(seconds):
    total_ms = int(round(seconds * 1000))
    hours, total_ms = divmod(total_ms, 3600000)
    minutes, total_ms = divmod(total_ms, 60000)
    whole, millis = divmod(total_ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole:02d},{millis:03d}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--render-dir", default=None)
    parser.add_argument("--voiceover-file", default=None)
    parser.add_argument("--music-file", default=None)
    parser.add_argument("--sfx-file", default=None)
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if args.voiceover_file:
        data["voiceover_file"] = args.voiceover_file
    if args.music_file:
        data["music_file"] = args.music_file
    if args.sfx_file:
        data["sfx_file"] = args.sfx_file
    fps = int(data.get("fps", 24))
    if fps <= 0:
        raise ValueError("fps must be positive")
    repo_root = manifest_path.parent.parent
    render_value = args.render_dir or data.get("render_directory", "renders/EP001")
    render_dir = Path(render_value)
    if not render_dir.is_absolute():
        render_dir = (manifest_path.parent / render_dir).resolve()
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    shots = data.get("shots", [])
    if not shots:
        raise ValueError("Edit manifest has no shots")

    temp_dir = Path(tempfile.mkdtemp(prefix=f"_{data.get('episode_id','episode')}_", dir=output.parent))
    concat_path = temp_dir / "frames.txt"
    subtitle_path = temp_dir / "subtitles.srt"
    concat = []
    subtitles = []
    cursor = 0.0

    for shot in shots:
        duration = float(shot["duration_seconds"])
        if duration <= 0:
            raise ValueError(f"Invalid duration for {shot['id']}")
        frame_count = max(1, int(round(duration * fps)))
        shot_dir = render_dir / shot["id"]
        for number in range(1, frame_count + 1):
            frame = shot_dir / f"frame_{number:04d}.png"
            if not frame.is_file():
                raise FileNotFoundError(f"Missing frame: {frame}")
            safe = str(frame.resolve()).replace("'", "'\\''")
            concat.extend([f"file '{safe}'", f"duration {1.0/fps:.10f}"])
        start, end = cursor, cursor + duration
        caption = str(shot.get("subtitle", "")).strip()
        if caption:
            subtitles.append(f"{len(subtitles)+1}\n{srt_time(start)} --> {srt_time(end)}\n{caption}\n")
        cursor = end

    # Concat demuxer needs the last image repeated without a duration line.
    last = shots[-1]
    last_count = max(1, int(round(float(last["duration_seconds"]) * fps)))
    last_frame = (render_dir / last["id"] / f"frame_{last_count:04d}.png").resolve()
    concat.append("file '" + str(last_frame).replace("'", "'\\''") + "'")
    concat_path.write_text("\n".join(concat) + "\n", encoding="utf-8")
    subtitle_path.write_text("\n".join(subtitles), encoding="utf-8")

    command = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
               "-f", "concat", "-safe", "0", "-i", str(concat_path)]
    audio_inputs = []
    for key in ("voiceover_file", "music_file", "sfx_file"):
        value = data.get(key)
        if value:
            audio = Path(value)
            if not audio.is_absolute():
                audio = repo_root / audio
            if not audio.is_file():
                raise FileNotFoundError(f"Missing {key}: {audio}")
            command += ["-i", str(audio)]
            audio_inputs.append(audio)

    style = data.get("subtitle_style", {})
    margin = int(style.get("margin_v", 150 if data.get("aspect_ratio") == "9:16" else 64))
    force_style = ",".join([
        "FontName=" + str(style.get("font_name", "DejaVu Sans")),
        "FontSize=" + str(style.get("font_size", 26 if data.get("aspect_ratio") == "9:16" else 32)),
        "MarginV=" + str(margin),
        "Outline=" + str(style.get("outline", 3)),
        "Shadow=1",
        "Alignment=2",
    ])
    vf = "subtitles=filename='" + ffmpeg_filter_path(subtitle_path) + "':force_style='" + force_style + "'"
    command += ["-vf", vf, "-r", str(fps), "-t", f"{cursor:.6f}",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart"]

    if audio_inputs:
        labels = []
        filters = []
        for index, audio in enumerate(audio_inputs, start=1):
            key = ('voiceover_file', 'music_file', 'sfx_file')[index - 1]
            volume = {'voiceover_file': '1.0', 'music_file': '0.16', 'sfx_file': '0.48'}[key]
            label = 'a' + str(index)
            filters.append('[' + str(index) + ':a]volume=' + volume + '[' + label + ']')
            labels.append('[' + label + ']')
        filters.append(''.join(labels) + 'amix=inputs=' + str(len(labels)) + ':duration=first:dropout_transition=2[aout]')
        command += ['-filter_complex', ';'.join(filters), '-map', '0:v:0', '-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    else:
        command += ['-map', '0:v:0', '-an']
    command.append(str(output))
    try:
        run(command)
    finally:
        if args.keep_temp:
            print("Temporary assembly files:", temp_dir)
        else:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
    print("MP4:", output)


if __name__ == "__main__":
    main()
