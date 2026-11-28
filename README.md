# DIMAS — Cerita di Balik Kehidupan

Serial animasi 3D slice-of-life tentang remaja Indonesia dan kehidupan warga Kompleks Cendana Asri.

## Produksi otomatis

### Jalankan lokal dengan satu perintah
Pasang Blender, FFmpeg, eSpeak/eSpeak-NG, Python 3.10+, dan dependensi Python:

```bash
python -m pip install -r requirements.txt
python scripts/run_production.py --episode EP001 --format shorts
python scripts/run_production.py --episode EP001 --format long
python scripts/run_production.py --episode EP002 --format shorts
python scripts/run_production.py --episode EP002 --format long
```

Hasil berada di folder `build/`.

### Jalankan melalui GitHub Actions
1. Buka [Render all DIMAS episode formats](https://github.com/rudy8965/Dimas/actions/workflows/render-all-episodes.yml).
2. Tekan **Run workflow** (atau workflow berjalan saat file trigger produksi diperbarui).
3. Sistem merender EP001 dan EP002 dalam format Shorts dan long-form.
4. Unduh artifact `*-ready-to-review` dari halaman Actions.

Setiap artifact berisi MP4 H.264 dengan subtitle, thumbnail 1280×720, WAV narasi panduan Indonesia, musik instrumental orisinal sintetis, efek suara sederhana, dan file Blender.

## Yang diotomatisasi
- Pembuatan scene Blender, karakter, set, props, dan aksi blocking.
- Pemeriksaan manifest, jumlah frame, resolusi, dan frame kosong.
- Render Shorts 1080×1920 dan long-form 1920×1080 pada 24 fps.
- Perakitan MP4, subtitle aman, narasi panduan, musik, dan efek suara.
- Thumbnail otomatis 1280×720.

## Status kualitas yang jujur
Karakter, rig, set, props, dan animasi saat ini adalah **procedural blockout**. Narasi eSpeak adalah suara sintetis panduan, bukan voice acting manusia. Musik dan efek suara dihasilkan secara prosedural dan perlu penilaian artistik. Belum ada facial rig/lip-sync final. Karena itu setiap MP4 harus ditonton dan diperiksa sebelum publikasi; jangan menganggap hasil otomatis sebagai animasi final premium.

## Episode saat ini
- EP001 — Pagi yang Hampir Terlambat.
- EP002 — Uang Jajan yang Hilang.

## Keamanan
Jangan commit GitHub token, API key, atau password. Gunakan GitHub Actions Secrets untuk kredensial.
