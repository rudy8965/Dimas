"""Create a provisional Indonesian narration WAV using the system eSpeak voice.

This is a replaceable synthetic guide track, not human voice acting.
"""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path


def wav_info(path):
    with wave.open(str(path), "rb") as wav:
        return wav.getparams(), wav.readframes(wav.getnframes())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--voice", default="id")
    parser.add_argument("--speed", type=int, default=175)
    args = parser.parse_args()
    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    fps = int(data.get("fps", 24))
    with tempfile.TemporaryDirectory(prefix="dimas_tts_") as temp:
        temp = Path(temp)
        segments = []
        params = None
        for index, shot in enumerate(data.get("shots", [])):
            text = str(shot.get("subtitle", "")).strip()
            if not text:
                segments.append(None)
                continue
            raw = temp / f"line_{index:03d}.wav"
            subprocess.run(["espeak", "-v", args.voice, "-s", str(args.speed), "-p", "45", "-a", "175", "-w", str(raw), text], check=True)
            info, frames = wav_info(raw)
            if params is None:
                params = info
            elif (info.nchannels, info.sampwidth, info.framerate) != (params.nchannels, params.sampwidth, params.framerate):
                raise RuntimeError("eSpeak produced inconsistent WAV formats")
            max_frames = max(1, int((float(shot["duration_seconds"]) - 0.25) * info.framerate))
            if len(frames) // info.nchannels // info.sampwidth > max_frames:
                ratio = (len(frames) // info.nchannels // info.sampwidth) / max_frames
                if ratio > 1.8:
                    raise RuntimeError(f"Narration for {shot['id']} is too long; shorten its subtitle text")
                sped = temp / f"line_{index:03d}_fit.wav"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-filter:a", f"atempo={ratio:.5f}", str(sped)], check=True)
                info, frames = wav_info(sped)
            segments.append((frames, info))
        if params is None:
            raise RuntimeError("No subtitle text available for narration")
        silence = b"\x00" * params.nchannels * params.sampwidth
        output_frames = bytearray()
        for shot, segment in zip(data["shots"], segments):
            target = int(round(float(shot["duration_seconds"]) * params.framerate))
            if segment is None:
                used = 0
            else:
                frames, info = segment
                output_frames.extend(frames)
                used = len(frames) // params.nchannels // params.sampwidth
            remaining = max(0, target - used)
            output_frames.extend(silence * remaining)
        with wave.open(str(output), "wb") as wav:
            wav.setnchannels(params.nchannels)
            wav.setsampwidth(params.sampwidth)
            wav.setframerate(params.framerate)
            wav.writeframes(output_frames)
    print("PROVISIONAL_INDONESIAN_VOICEOVER:", output)


if __name__ == "__main__":
    main()
