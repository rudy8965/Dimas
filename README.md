# DIMAS — Cerita di Balik Kehidupan

Serial animasi 3D tentang kehidupan remaja Indonesia, keluarga, persahabatan, sekolah, dan keseharian warga Kompleks Cendana Asri.

## Status produksi

- Fondasi cerita, karakter, dunia, prompt, dan dua paket episode: tersedia.
- Generator Blender, rig dasar, gerakan blocking, set, dan properti: tersedia pada tahap **blockout**.
- Validasi manifest dan workflow GitHub Actions: tersedia; hasil build terbaru harus berstatus sukses sebelum dianggap terverifikasi.
- Model final bertekstur, facial rig/lip-sync, animasi final, suara, musik, render final, dan persetujuan kualitas: **belum selesai**.

Jangan menganggap blockout sebagai aset final atau mengunggah hasil render tanpa pemeriksaan visual dan audio.

## Arah visual kanonis

Animasi 3D modern yang detail dan lembut, dengan siluet karakter sedikit geometris/blocky dan proporsi stylized. Bukan pixel art, bukan sprite 2D, dan bukan desain generik yang terlalu bulat. Pertahankan identitas karakter, rambut, kostum, proporsi, dan ciri visual pada seluruh sudut kamera serta episode.

## Mulai dari sini

1. Baca `docs/CHARACTER_BIBLE.md`, `docs/WORLD_BIBLE.md`, dan `docs/CONTINUITY_RULES.md`.
2. Periksa `assets/ASSET_STATUS.md` dan `docs/PROJECT_COMPLETION_MATRIX.md`.
3. Jalankan pemeriksaan lokal: `python scripts/validate_project.py`.
4. Buka tab **Actions** di GitHub dan jalankan workflow yang diperlukan.
5. Periksa semua frame, subtitle, suara, dan thumbnail sebelum publikasi.

## Isi repositori

- `docs/` — character bible, world bible, kontinuitas, pipeline, spesifikasi video.
- `prompts/` — prompt visual, karakter, lingkungan, animasi, dan audio.
- `episodes/` — naskah, storyboard, rencana musim, dan manifest shot/edit.
- `assets/` — struktur penyimpanan aset karakter, lingkungan, properti, animasi, audio, dan referensi.
- `blender/` — generator scene, validator scene, dan renderer shot.
- `scripts/` — validasi proyek, assembly MP4/subtitle, dan thumbnail.
- `.github/workflows/` — validasi, build preview, dan render episode.

## Episode yang tersedia

- **EP001 — Pagi yang Hampir Terlambat**: naskah, manifest Shorts, manifest long-form, dan manifest edit.
- **EP002 — Uang Jajan yang Hilang**: naskah, manifest Shorts, manifest long-form, properti cerita, dan aksi karakter pendukung.

## Render otomatis

Buka [Render DIMAS episode video](https://github.com/rudy8965/Dimas/actions/workflows/render-episode.yml), pilih **Run workflow**, pilih episode dan format, lalu jalankan. Jika selesai sukses, unduh artifact pada halaman run. Workflow merender seluruh frame, merakit MP4 bersubtitle, dan membuat thumbnail sederhana.

**Catatan audio:** workflow tidak membuat narasi atau musik secara otomatis. File audio berlisensi harus disediakan dan jalurnya diatur pada manifest edit. Tanpa file audio, video akan tanpa suara dengan subtitle.

**Catatan kualitas:** model dan gerakan saat ini adalah blockout prosedural. Thumbnail dibuat otomatis dari frame render, bukan ilustrasi final. Selalu tinjau hasil sebelum dipublikasikan.

## Format pengiriman

- Shorts: 1080 × 1920, 9:16.
- Long-form: 1920 × 1080, 16:9.
- Subtitle dan judul harus berada dalam safe area dan tidak menutupi aksi penting.

## Keamanan

Jangan menyimpan Personal Access Token, API key, password, atau kredensial di repositori. Gunakan GitHub Actions Secrets. Jika token pernah terlanjur dibagikan, cabut token tersebut dan buat token baru melalui pengaturan GitHub.
