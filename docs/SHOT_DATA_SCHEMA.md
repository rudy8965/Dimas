# Shot Data Schema

Each shot in an episode manifest should include:
- `id`: stable shot identifier, e.g. `ep001_sh010`.
- `duration_seconds`: positive number.
- `location`, `time_of_day`, `weather`.
- `characters`: list of canonical character IDs.
- `action`: visible physical action, written as an observable verb phrase.
- `emotion`: acting direction.
- `camera`: shot size, angle, movement, lens intent.
- `dialogue` or `narration`: exact spoken text.
- `audio_cues`: ambience, foley, SFX, music.
- `continuity`: props, costume, screen direction, preceding/following state.
- `aspect_ratio`: `9:16` or `16:9`.

Example:

```json
{
  "id": "ep001_sh010",
  "duration_seconds": 4.5,
  "location": "dimas_house_kitchen",
  "time_of_day": "morning",
  "characters": ["dimas", "sri"],
  "action": "Dimas grabs his school bag and hurries toward the front door",
  "emotion": "rushed but playful",
  "camera": "medium tracking shot, eye level",
  "narration": "Pagi itu, Dimas hampir terlambat lagi.",
  "audio_cues": ["footsteps", "bag zipper", "morning ambience"],
  "continuity": "Bag begins on chair; ends on Dimas shoulder",
  "aspect_ratio": "9:16"
}
```
