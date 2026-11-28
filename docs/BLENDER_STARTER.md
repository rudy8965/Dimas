# Blender Starter Asset Generator

## Requirements
- Blender with Python API support for mesh, armature, animation, Workbench rendering, and background execution.
- Run from repository root:

```bash
blender --background --python blender/generate_dimas_assets.py
```

The script creates `dimas_starter_scene.blend` and a preview render in the current working directory. It builds stylized primitive-based Dimas, Bimo, Reno, Nisa, a neighborhood street blockout, camera, lighting, and a starter Dimas armature. Dimas' body-part meshes receive rigid vertex-group weights and armature modifiers, and the walk-blocking action includes alternating thigh and arm poses plus root motion.

## Important limitations
This is an early procedural blockout, not a finished production character pack:
- Body parts are rigid-weighted to bones; smooth deformation, weight painting, corrective shapes, and polished joint topology are not included.
- Facial controls, detailed hands, clothing simulation, detailed textures, groomed hair, and production-ready deformation are not included.
- The walk action is a simple blocking cycle, not a polished or physically validated walk.
- Supporting characters are placeholders and need individual approved model sheets and rigs.
- Environment is a layout blockout, not a finished detailed set.

Use the generated scene as a starting point for artist refinement. Do not label generated files as final assets until they pass review and the Blender build workflow succeeds.
