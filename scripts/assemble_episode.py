"""Assemble rendered DIMAS shot PNG sequences into MP4 with subtitles/audio.

Requires FFmpeg with the subtitles (libass) filter. Render full sequences first.
"""
import argparse
import json
import os
import subprocess


def run(command):
    print("+", " ".join(command))
    subprocess.run(command, check=True)


def ffmpeg_escape_path(path):
    # Escape characters interpreted by FFmpeg filter syntax.
    return os.path.abspath(path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--render-dir", default=None)
    parser.add_argument("--keep-temp", action="store_true")
    args = parser.parse_args()

    with open(args.manifest, encoding="utf-8") as handle:
        data = json.load(handle)
    fps = int(data.get("fps", 24))
    if fps <= 0:
        raise ValueError("fps must be positive")
    base = os.path.dirname(os.path.abspath(args.manifest))
    render_dir = args.render_dir or data.get("render_directory", "renders/EP001")
    if not os.path.isabs(render_dir):
        render_dir = os.path.abspath(os.path.join(base, "..", render_dir))
    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)

    episode_id = data["episode_id"]
    temp_dir = os.path.join(os.path.dirname(output) or ".", "_" + episode_id + "_assembly")
    os.makedirs(temp_dir, exist_ok=True)
    concat_path = os.path.join(temp_dir, "frames.txt")
    subtitle_path = os.path.join(temp_dir, episode_id + ".srt")

    concat_lines = []
    subtitle_lines = []
    cursor = 0.0

    def timestamp(seconds):
        milliseconds = int(round(seconds * 1000))
        hours, milliseconds = divmod(milliseconds, 3600000)
        minutes, milliseconds = divmod(milliseconds, 60000)
        seconds_int, milliseconds = divmod(milliseconds, 1000)
        return "%02d:%02d:%02d,%03d" % (hours, minutes, seconds_int, milliseconds)

    shots = data.get("shots", [])
    if not shots:
        raise ValueError("Manifest has no shots")

    for shot in shots:
        shot_dir = os.path.join(render_dir, shot["id"])
        frame_count = max(1, int(round(float(shot["duration_seconds"]) * fps)))
        for frame_number in range(1, frame_count + 1):
            frame_path = os.path.join(shot_dir, "frame_%04d.png" % frame_number)
            if not os.path.isfile(frame_path):
                raise FileNotFoundError("Missing rendered frame: " + frame_path)
            concat_lines.append("file '%s'" % frame_path.replace("'", "'\\''"))
            concat_lines.append("duration %.8f" % (1.0 / fps))

        start = cursor
        end = cursor + float(shot["duration_seconds"])
        subtitle = shot.get("subtitle", "").strip()
        if subtitle:
            subtitle_lines.append(
                "%d\\n%s --> %s\\n%s\\n"
                % (len(subtitle_lines) + 1, timestamp(start), timestamp(end), subtitle)
            )
        cursor = end

    last_shot = shots[-1]
    last_count = max(1, int(round(float(last_shot["duration_seconds"]) * fps)))
    last_frame = os.path.join(render_dir, last_shot["id"], "frame_%04d.png" % last_count)
    concat_lines.append("file '%s'" % last_frame.replace("'", "'\\''"))

    with open(concat_path, "w", encoding="utf-8") as handle:
        handle.write("\\n".join(concat_lines) + "\\n")
    with open(subtitle_path, "w", encoding="utf-8") as handle:
        handle.write("\\n".join(subtitle_lines))

    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_path]
    audio_inputs = []
    for key in ("voiceover_file", "music_file"):
        audio_path = data.get(key)
        if audio_path:
            full_path = audio_path if os.path.isabs(audio_path) else os.path.abspath(os.path.join(base, "..", audio_path))
            if not os.path.isfile(full_path):
                raise FileNotFoundError("Missing audio file: " + full_path)
            command += ["-i", full_path]
            audio_inputs.append(full_path)

    style = data.get("subtitle_style", {})
    style_parts = [
        "FontName=" + str(style.get("font_name", "Arial")),
        "FontSize=" + str(style.get("font_size", 22)),
        "MarginV=" + str(style.get("margin_v", 72)),
        "Outline=" + str(style.get("outline", 2)),
        "Alignment=2",
    ]
    subtitle_filter = "subtitles=filename='%s':force_style='%s'" % (
        ffmpeg_escape_path(subtitle_path), ",".join(style_parts)
    )
    command += [
        "-vf", subtitle_filter,
        "-r", str(fps),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-t", str(cursor),
    ]

    if len(audio_inputs) == 2:
        command += [
            "-filter_complex",
            "[1:a]volume=1.0[vo];[2:a]volume=0.18[mu];[vo][mu]amix=inputs=2:duration=longest:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]", "-c:a", "aac",
        ]
    elif len(audio_inputs) == 1:
        command += ["-map", "0:v", "-map", "1:a", "-c:a", "aac"]
    else:
        command += ["-an"]

    command += [output]
    run(command)
    print("MP4:", output)
    print("SRT:", subtitle_path)
    print("Temporary assembly files retained at:", temp_dir)


if __name__ == "__main__":
    main()
