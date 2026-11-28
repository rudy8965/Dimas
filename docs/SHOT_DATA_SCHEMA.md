# Shot manifest — schema and usage

Episode manifests are JSON files stored in `episodes/`. Each shot defines the visible action, camera, framing, duration, characters, and continuity context. The current starter renderer supports Dimas, Raka, Ibu Sri, and Bu Tini with per-shot action selection. Shorts full renders are 1080×1920 and long-form full renders are 1920×1080; CI preview-only renders use half-resolution frames.

## Required episode fields
- `episode_id`, `title`, `fps`, `resolution`, `shots`.
- Each shot: `id`, `duration_seconds`, `aspect_ratio`, `location`, `characters`, `action`, `description`, `camera`. Optional `environment_collection` selects a dedicated environment set. The renderer hides the other sets and offsets the camera and cast to the selected set origin. Optional `character_actions` overrides default idle clips for supporting characters; optional `props` selects story props for that shot.
- `camera`: `location` `[x,y,z]`, `rotation_euler_degrees` `[x,y,z]`, and `lens`. Shot frame count is calculated from `duration_seconds × fps`; action clips are looped to fill the shot duration.

## Supported action names
- `DIMAS_IDLE_BREATHING`
- `DIMAS_WALK_BLOCKOUT`
- `DIMAS_RUN_BLOCKOUT`
- `DIMAS_JUMP_BLOCKOUT`

## Example and execution
See `episodes/EP001_shots.json`.

Validate against the generated Blender scene:

```bash
blender --background dimas_starter_scene.blend --python blender/assemble_shots.py -- --manifest episodes/EP001_shots.json --validate-only
```

Render PNG frame sequences per shot:

```bash
blender --background dimas_starter_scene.blend --python blender/assemble_shots.py -- --manifest episodes/EP001_shots.json --output renders/EP001 --render
```

The renderer creates image sequences. Add `--preview-only` with `--render` to render only the first frame of each shot at half resolution as a quick smoke test. Full renders use 1080×1920 for Shorts and 1920×1080 for long-form. Audio mixing, subtitles, final MP4 assembly, location-specific set dressing, and production-quality animation are not yet included.

## Assembly video MP4 + subtitle

Set subtitle text and optional audio paths in `episodes/EP001_edit.json`. After rendering the complete PNG sequences (not preview-only), install FFmpeg and run:

```bash
python scripts/assemble_episode.py --manifest episodes/EP001_edit.json --output build/EP001.mp4
```

The script checks that every expected frame exists, writes an SRT subtitle file, and assembles an H.264 MP4. Voiceover and music are optional; set `voiceover_file` and `music_file` to paths relative to the repository root when available. This is an editing/assembly utility, not an automatic narration generator. Balance and ducking of multiple audio tracks are not yet implemented.

## Multiple characters and story props

The renderer supports Dimas plus the currently rigged blockout cast Raka, Ibu Sri, and Bu Tini. Add IDs to each shot's `characters` array; optional `character_actions` can override the default idle action for a supporting character. Episode 02 prop names can be listed in the optional `props` array. The renderer hides props not listed for the current shot and stages the Episode 02 prop collection relative to the selected environment origin.

## One-click full video workflow

Open GitHub Actions → **Render DIMAS episode video** → Run workflow. Choose EP001 or EP002 and Shorts or long-form. The workflow generates the Blender scene, validates the selected manifest, renders all frames, assembles MP4 with subtitles, creates a 1280×720 thumbnail, and uploads the results as a downloadable workflow artifact. This requires GitHub Actions to be enabled and available minutes. Audio is optional and is not synthesized: add licensed voiceover/music files and set their paths in the matching edit manifest before running.
