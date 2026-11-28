# DIMAS — Final Character Model Quality Specification

This specification supersedes the current procedural blockout as the acceptance target. A Blender file that merely contains primitive assemblies is a layout proxy, not a final character asset.

## Visual target
- Modern stylized 3D animation character; softly rendered materials and a slightly geometric/blocky silhouette with rounded transitions.
- Match the approved Dimas design: Indonesian teenage boy, age 16; dark-brown curly slightly messy hair; plain black T-shirt; slate-grey cargo pants; black-and-white sneakers; black wristband.
- Avoid pixel-art/sprite styling, flat 2D cut-outs, low-poly placeholder appearance, and generic toy-like proportions.
- Preserve the same face, hair silhouette, body proportions, costume, palette and accessories across every camera angle and episode.

## Required model construction

### Head and face
- Purpose-built head mesh with clean, deformation-friendly topology; no sphere-stack head.
- Readable cheek/jaw transition, ears, nose bridge and tip, eyelids, brows, lips and mouth cavity.
- Separate controllable upper/lower eyelids and brows; eye aim controls; mouth shapes for Indonesian phonemes and emotional poses.
- Curly hair built as a coherent hairstyle silhouette with layered locks and controlled clump variation. No evenly spaced identical ball curls.
- Minimum expression set: neutral, happy, laugh, sad, angry, surprised, confused, embarrassed, afraid and thinking.

### Body and clothing
- Age-appropriate teenage proportions with clean shoulder, elbow, wrist, hip, knee and ankle landmarks.
- T-shirt has collar, sleeves, hem, believable thickness and subtle fabric folds.
- Cargo trousers have waistband, seams, side pockets with flaps, knee folds and ankle openings.
- Sneakers have distinct upper, toe cap, tongue, laces, midsole and outsole.
- Wristband is fitted to the wrist and follows arm deformation.
- Hands have separated fingers and a usable thumb; no mitten hands for close/medium shots.

### Technical asset quality
- Clean quad-dominant topology in deformation zones; no visible intersections or floating costume parts.
- UVs, packed PBR textures and consistent texel density. Include base color, roughness and normal maps where appropriate.
- Principled materials with controlled roughness; skin, hair, cotton, twill, rubber and shoe materials must read differently under the same light.
- Full body armature with IK/FK limbs, foot roll, hand controls, torso/head controls and facial rig.
- Tested skin weights for walk, run, sit, reach, turn, crouch and expressive acting poses.
- Neutral, front, side, back and 3/4 turntable renders; expression sheet; scale chart; wireframe and material preview.

## Review gates
1. **Silhouette gate:** recognizable as Dimas in flat silhouette and from front/side/back/3-4 views.
2. **Identity gate:** hair, face, outfit and wristband match the approved character canon exactly.
3. **Close-up gate:** eyes, mouth, hair locks, fabric and shoes remain convincing in close and medium shots.
4. **Deformation gate:** no obvious mesh collapse, clipping, detached parts or foot sliding in test actions.
5. **Delivery gate:** editable Blender file, packed textures, documented rig controls, turntable renders and a versioned asset manifest.

## Current repository status
The existing blender/generate_dimas_assets.py creates a procedural blockout and starter rigid-weighted rig. It is useful for camera/layout tests only and does not pass this final-model specification. Do not label it final or use its preview as proof of final character quality. The model must pass all review gates before replacing the blockout in episode renders.
