# Shot manifest — schema and usage

Episode manifests are JSON files stored in `episodes/`. Each shot defines the visible action, camera, framing, duration, characters, and continuity context. The current starter renderer supports Dimas, Raka, Ibu Sri, and Bu Tini with per-shot action selection.

## Required episode fields

- `episode_id`, `title`, `fps`, `resolution`, `shots`.
- Each shot: `id`, `duration_seconds`, `aspect_ratio`, `location`, `characters`, `action`, `description`, `camera`.
- Optional `environment_collection` selects a dedicated environment set.
- Optional `character_actions` overrides default idle clips for supporting characters.
- Optional `props` selects story props for that shot.
- `camera`: `location` [x,y,z], `rotation_euler_degrees` [x,y,z], and `lens`.
- Shot frame count is calculated from `duration_seconds × fps`; action clips are looped to fill the shot duration.

## Starter action names

- Dimas: `DIMAS_IDLE_BREATHING`, `DIMAS_WALK_BLOCKOUT`, `DIMAS_RUN_BLOCKOUT`, `DIMAS_JUMP_BLOCKOUT`, `DIMAS_SEARCH_BLOCKOUT`, `DIMAS_APOLOGIZE_BLOCKOUT`.
- Raka: `RAKA_IDLE_BREATHING`, `RAKA_WALK_BLOCKOUT`, `RAKA_REACT_BLOCKOUT`.
- Ibu Sri: `IBU_SRI_IDLE_BREATHING`, `IBU_SRI_WALK_BLOCKOUT`, `IBU_SRI_TALK_BLOCKOUT`.
- Bu Tini: `BU_TINI_IDLE_BREATHING`, `BU_TINI_WALK_BLOCKOUT`, `BU_TINI_TALK_BLOCKOUT`.

## Validate and render

Validate a manifest against a generated Blender scene:

```bash
blender --background dimas_starter_scene.blend --python blender/assemble_shots.py -- --manifest episodes/EP001_shots.json --validate-only
```

Render PNG sequences per shot:

```bash
blender --background dimas_starter_scene.blend --python blender/assemble_shots.py -- --manifest episodes/EP001_shots.json --output renders/EP001 --render
```

Add `--preview-only` with `--render` to render only the first frame of each shot at half resolution. Full renders use 1080×1920 for Shorts and 1920×1080 for long-form.

## Assemble MP4 and subtitles

After rendering complete PNG sequences (not preview-only), run:

```bash
python scripts/assemble_episode.py --manifest episodes/EP001_edit.json --output build/EP001.mp4
```

The assembler checks every expected frame, writes an SRT subtitle track, and exports H.264 MP4 with FFmpeg. Voiceover and music are optional; set `voiceover_file` and `music_file` in the edit manifest to repository-relative paths. This is not an automatic narration generator. Without audio files, the video is silent and retains subtitles.

## One-click GitHub Actions

Open GitHub Actions → **Render DIMAS episode video** → **Run workflow**. Choose EP001 or EP002 and Shorts or long-form. The workflow generates the Blender scene, validates the selected manifest, renders every frame, assembles the MP4 with subtitles, creates a 1280×720 thumbnail, and uploads a review artifact. GitHub Actions must be enabled and available minutes must remain.

## Production limitations

The generated characters, environments, props, and animation are procedural blockouts. They are not final textured models or polished animation. There is no facial rig/lip-sync or automatic voice/music generation. Inspect the complete render, check continuity and safe areas, add licensed audio, and watch the final MP4 before publication.
