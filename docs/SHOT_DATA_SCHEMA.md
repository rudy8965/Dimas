# Shot manifest — schema and usage

Episode manifests are JSON files stored in `episodes/`. Each shot defines the visible action, camera, framing, duration, characters, and continuity context. The current starter renderer supports Dimas and four blockout actions.

## Required episode fields
- `episode_id`, `title`, `fps`, `resolution`, `shots`.
- Each shot: `id`, `duration_seconds`, `aspect_ratio`, `location`, `characters`, `action`, `description`, `camera`.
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

The renderer creates image sequences. Add `--preview-only` with `--render` to render only the first frame of each shot as a quick smoke test. GitHub Actions runs this preview render for all shots and includes the PNGs in its artifact. Audio mixing, subtitles, final MP4 assembly, location-specific set dressing, and production-quality animation are not yet included.
