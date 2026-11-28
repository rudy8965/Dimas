# Video Delivery Specification

## Output
- Shorts: 1080 × 1920 (9:16), H.264 MP4, 24 fps.
- Long-form: 1920 × 1080 (16:9), H.264 MP4, 24 fps.
- Subtitles are embedded and also written as SRT during assembly.
- Thumbnail: 1280 × 720 PNG, generated from the first rendered frame.

## Automated production
GitHub Actions workflow **Render DIMAS episode video** accepts EP001/EP002 and Shorts/long-form. It builds the Blender scene, validates the shot manifest, renders every frame, checks frame count/resolution/blank frames, generates a provisional Indonesian narration track, assembles MP4 with subtitles, and creates a thumbnail. The result is uploaded as an artifact.

## Narration
The workflow currently uses the system eSpeak Indonesian voice to create a **synthetic guide narration** from each shot's subtitle. It is a temporary production aid, not human voice acting. Review pronunciation, timing, emotion, and character distinction before publication. Replace the WAV with a recorded or professionally generated voiceover when available. No background music or sound effects are automatically included.

## Acceptance checklist
- [ ] All expected frames exist and pass automated blank-frame and resolution checks.
- [ ] Character identity, wardrobe, props, and locations remain continuous.
- [ ] Camera framing and character motion match the narration.
- [ ] Subtitle text, spelling, timing, and safe areas are reviewed.
- [ ] Narration pronunciation and timing are reviewed.
- [ ] Music and sound effects are licensed and mixed appropriately.
- [ ] MP4 and thumbnail are watched/viewed before upload.
