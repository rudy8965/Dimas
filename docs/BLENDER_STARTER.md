# Blender Starter Asset Generator

## Requirements
- Blender with Python API support for mesh, armature, animation, Workbench rendering, and background execution.
- Run from repository root:

```bash
blender --background --python blender/generate_dimas_assets.py
```

The script creates `dimas_starter_scene.blend` and a preview render in the current working directory. It builds stylized primitive-based Dimas, Bimo, Reno, Nisa, a neighborhood street blockout plus five separate reusable environment collections: Dimas house interior, SMA Cendana Asri, Warung Bu Tini, pos ronda, and taman kompleks. Each set has its own layout and props and is staged apart from the street blockout for independent camera setup. The scene also includes camera, lighting, and a starter Dimas armature. Character blockouts include layered eye details, brows, ears, a mouth, curls, cargo pockets, cuffs, and sneaker details. The street set includes lane markings, curbs, drainage grates, trees, fences, lamps, and a complex entrance sign. Dimas' body-part meshes receive rigid vertex-group weights and armature modifiers, and a reusable action library: walk (with root motion), run, idle-breathing, and jump blocking clips. The walk clip is active by default; the other clips are stored as named Blender actions for selection in the Action Editor.

## Important limitations
This is an early procedural blockout, not a finished production character pack:
- Body parts are rigid-weighted to bones; smooth deformation, weight painting, corrective shapes, and polished joint topology are not included.
- Facial controls, detailed hands, clothing simulation, detailed textures, groomed hair, and production-ready deformation are not included.
- Walk, run, idle, and jump are early blocking clips; they are not polished, foot-locked, or physically validated animation cycles.
- Supporting characters are placeholders and need individual approved model sheets and rigs.
- The five dedicated environment collections are layout blockouts, not finished detailed sets; their spatial placement is for staging and must be reframed with per-shot cameras.

Use the generated scene as a starting point for artist refinement. Do not label generated files as final assets until they pass review and the Blender build workflow succeeds.
