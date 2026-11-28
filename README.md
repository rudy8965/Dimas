# DIMAS — Cerita di Balik Kehidupan

Serial animasi 3D slice-of-life tentang remaja Indonesia dan kehidupan warga Kompleks Cendana Asri.

## Mulai produksi
1. Baca `docs/CHARACTER_BIBLE.md`, `docs/WORLD_BIBLE.md`, dan `docs/CONTINUITY_RULES.md`.
2. Buka [Render DIMAS episode video](https://github.com/rudy8965/Dimas/actions/workflows/render-episode.yml).
3. Tekan **Run workflow**, pilih EP001 atau EP002, lalu pilih Shorts atau long-form.
4. Setelah workflow sukses, unduh artifact `*-ready-to-review` dari halaman run. Isinya MP4, thumbnail, WAV narasi sementara, dan file Blender.

## Otomasi yang tersedia
- Blender scene generation dan shot rendering.
- Manifest validation dan automated frame checks (missing frames, resolution, blank/near-uniform images).
- MP4 H.264 assembly dan embedded subtitles.
- Thumbnail 1280×720.
- Synthetic Indonesian guide narration using eSpeak, generated from subtitle text.

## Status kualitas
Model, rig, set, properti, dan animasi yang ada masih **procedural blockout**. TTS merupakan suara panduan sintetis, bukan voice acting final. Musik dan sound effects belum dibuat. Lakukan review visual/audio menyeluruh sebelum mengunggah episode.

## Episode
- EP001 — Pagi yang Hampir Terlambat.
- EP002 — Uang Jajan yang Hilang.

## Security
Jangan commit GitHub token, API key, atau password. Gunakan GitHub Actions Secrets untuk kredensial.
