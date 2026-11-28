# Project Completion Matrix

## Current delivery status

| Deliverable | Current state | Remaining before publication |
|---|---|---|
| Story world and character canon | Documented | Final visual approvals and continuity review |
| EP001 and EP002 scripts | Drafted | Editorial and dialogue polish |
| Shorts and long-form manifests | Created and structurally validated | Final editorial approval |
| Character models and rigs | Procedural Blender blockouts; selected cast has starter rigs | Final topology, textures, polished skinning, facial rigs |
| Environments and props | Procedural blockout sets and story props | Detailed set dressing, UVs, final materials |
| Animation | Starter blocking clips and per-shot action selection | Polished acting, transitions, facial animation, lip-sync |
| Frame rendering | Blender build and preview pipeline passed; blank/missing frame gate added | Full renders must complete and be visually reviewed |
| Voice | Indonesian eSpeak guide narration integrated into batch workflow | Human/professional voice acting, pronunciation and emotion review |
| Music and sound effects | Not generated | Licensed music, ambience, foley and mix |
| MP4 and subtitles | FFmpeg H.264/subtitle assembly pipeline committed | Inspect each exported file end-to-end |
| Thumbnail | Automatic 1280×720 frame-based generator | Final art direction and approval |
| Batch production | GitHub Actions matrix workflow for EP001/EP002 Shorts/long-form | Confirm all four artifacts complete successfully |

## Batch render
The repository contains a batch workflow that renders all four current deliverables. It is triggered by the file `production/RENDER_ALL_EPISODES.trigger` or manually from GitHub Actions. The run status and artifacts are available in the repository's Actions tab.

## Definition of publish-ready
A successful code validation or Blender preview is not the same as a publish-ready episode. Publish only after all expected frames are rendered, the MP4 is checked, character motion and continuity are approved, subtitles are reviewed in safe areas, voiceover is checked, and licensed music/SFX are added where required.

## Honest asset status
Current characters, environments, props, and animation remain procedural blockouts. The integrated eSpeak voice is a temporary synthetic guide track, not final voice acting. The workflow does not create music or sound effects automatically.
