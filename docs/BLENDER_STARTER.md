# Blender Starter Asset Generator

## Requirements
- Blender 4.2 or newer (tested conceptually against the bpy API; validate in your installed Blender version).
- Run from repository root:

```bash
blender --background --python blender/generate_dimas_assets.py
```

The script creates `dimas_starter_scene.blend` and a preview render path in the current Blender working directory. It builds a stylized primitive-based Dimas, Bimo, Reno, Nisa, a simple neighborhood street blockout, camera, light, a starter armature for Dimas, and a root-motion blocking action.

## Important limitations
This is a procedural blockout asset generator, not a finished production character pack:
- Mesh parts are not yet skinned/weighted to the armature.
- Facial rig, hand topology, clothing simulation, detailed textures, hair grooming, and production-ready deformation are not included.
- The generated supporting characters are placeholders and need individual approved model sheets.
- Walk action is root-motion blocking, not a polished character walk cycle.
- Environment is a layout blockout, not a finished detailed set.

Use the generated scene as a starting point for artist refinement. Do not label generated files as final assets until they pass review.
