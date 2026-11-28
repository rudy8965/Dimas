# DIMAS — Cerita di Balik Kehidupan

Proyek produksi serial animasi 3D tentang kehidupan remaja Indonesia, keluarga, persahabatan, sekolah, dan keseharian warga Kompleks Cendana Asri.

## Status proyek
- Fondasi kreatif dan dokumentasi produksi: tersedia.
- Prompt visual, karakter, lokasi, gerakan, audio, dan storyboard: tersedia.
- Validasi repositori melalui GitHub Actions: tersedia.
- Model 3D, rig, animasi final, rekaman suara, musik, dan render episode: **belum dibuat**; perlu diproduksi menggunakan Blender atau layanan aset/audio yang dipilih.

## Arah visual kanonis
Animasi 3D modern yang detail dan lembut, dengan siluet karakter sedikit geometris/blocky dan proporsi stylized. Bukan pixel art, bukan sprite 2D, dan bukan desain generik yang terlalu bulat. Pertahankan identitas karakter pada seluruh sudut kamera, ekspresi, kostum, dan episode.

## Struktur
- `docs/` — character bible, world bible, aturan kontinuitas, pipeline.
- `prompts/` — prompt visual dan gerak yang dapat digunakan ulang.
- `episodes/` — template naskah dan storyboard.
- `assets/` — spesifikasi dan tempat penyimpanan aset produksi.
- `config/` — contoh konfigurasi tanpa kredensial.
- `scripts/` — pemeriksaan dasar proyek.
- `.github/workflows/` — validasi otomatis.

## Blender starter generator\n\nAda generator blockout awal di `blender/generate_dimas_assets.py`. Jalankan sesuai `docs/BLENDER_STARTER.md` menggunakan Blender. Generator ini membuat karakter primitif, rig kontrol dasar, root-motion blocking, dan street blockout; bukan model/animasi final.\n\n## Memulai
1. Baca `docs/CHARACTER_BIBLE.md` dan `docs/WORLD_BIBLE.md`.
2. Ikuti `docs/PRODUCTION_PIPELINE.md`.
3. Salin template dari `episodes/EPISODE_TEMPLATE.md`.
4. Buat aset berdasarkan prompt di `prompts/`.
5. Simpan file model, audio, dan render pada folder `assets/` atau penyimpanan besar eksternal; jangan commit file rahasia.

## Format video
- Shorts: 9:16, safe area subtitle dan judul.
- Long-form: 16:9, komposisi sinematik dengan safe area yang sama-sama diperhatikan.
- Semua aksi visual harus menggambarkan kejadian yang sedang dinarasikan.

## Keamanan
Jangan pernah menyimpan Personal Access Token, API key, password, atau kredensial di repositori. Gunakan GitHub Actions Secrets.

Lihat [status aset](assets/ASSET_STATUS.md) sebelum menganggap suatu aset telah selesai.

## Shot manifest dan rendering

Contoh shot data untuk episode pertama ada di `episodes/EP001_shots.json`. Blender helper `blender/assemble_shots.py` memvalidasi manifest terhadap rig dan action yang tersedia, lalu dapat merender PNG sequence per shot. GitHub Actions menjalankan validasi manifest setelah scene berhasil dibuat. Perintah manual dan batasan pipeline ada di `docs/SHOT_DATA_SCHEMA.md`.

## MP4 assembly and subtitles

Episode 001 has separate, consistent framing manifests for each delivery format:
- Shorts 9:16: `episodes/EP001_shots.json` + `episodes/EP001_edit.json` (renders to `renders/EP001`).
- Long-form 16:9: `episodes/EP001_shots_long.json` + `episodes/EP001_edit_long.json` (renders to `renders/EP001_LONG`).

Render one format at a time using its matching shot manifest, then run `scripts/assemble_episode.py` with the matching edit manifest and FFmpeg. Keeping separate render folders prevents one format from overwriting the other. The starter workflow currently renders quick first-frame previews; full PNG sequences and final MP4 still require the full render and assembly commands. See `docs/SHOT_DATA_SCHEMA.md` for commands and limitations.


## Episode 02 — Uang Jajan yang Hilang

Paket produksi awal Episode 02 tersedia dalam `episodes/EP002_Uang_Jajan_yang_Hilang.md`, manifest shot vertikal dan widescreen (`EP002_shots*.json`), serta manifest subtitle/edit (`EP002_edit*.json`). Manifest ini dapat divalidasi dan dipakai untuk render preview menggunakan pipeline Blender yang sama seperti EP001. Statusnya masih script/storyboard + blockout; karakter pendukung dan properti khusus belum menjadi aset final.
