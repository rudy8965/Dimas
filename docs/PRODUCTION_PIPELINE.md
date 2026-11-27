# Production Pipeline

## Tahap 1 — Pengembangan cerita
- Tentukan premis, konflik, tujuan karakter, dan payoff.
- Buat naskah dengan hook, escalation, momen emosional/komedi, dan ending yang memuaskan.
- Pastikan dialog natural dalam bahasa Indonesia.

## Tahap 2 — Breakdown visual
- Pecah naskah menjadi beat visual.
- Setiap beat berisi narasi/dialog, aksi karakter, lokasi, shot, gerakan kamera, durasi, dan kebutuhan audio.
- Jangan menulis shot hanya sebagai pose statis.

## Tahap 3 — Aset
- Buat model sheet dan turnaround.
- Buat model 3D, UV/material, rig, facial controls, dan library gerak.
- Buat set modular untuk lokasi dan properti.
- Catat status setiap aset pada `assets/ASSET_STATUS.md`.

## Tahap 4 — Animatic
- Susun storyboard dengan timing.
- Tempatkan scratch voice-over, musik sementara, dan efek suara.
- Periksa ritme, keterbacaan aksi, serta durasi.

## Tahap 5 — Produksi
- Blocking karakter dan kamera.
- Polish gerak tubuh, wajah, kontak kaki/tangan, secondary motion.
- Lighting, render, compositing, dan color grade.
- Pastikan gerak karakter mengikuti isi narasi.

## Tahap 6 — Audio dan finishing
- Rekam/generate voice-over dengan izin penggunaan yang sesuai.
- Tambahkan ambience, foley, SFX, dan musik berlisensi.
- Mixing: dialog paling jelas; musik tidak menutupi narasi.

## Tahap 7 — Ekspor dan QC
- Shorts: 1080x1920, 9:16.
- Long-form: 1920x1080, 16:9.
- Subtitle berada dalam safe area, tidak menempel tepi dan tidak menutupi wajah/aksi penting.
- Judul berada di area aman bagian atas; thumbnail dibuat sebagai file terpisah setelah episode final disetujui.
- Periksa ejaan, sinkronisasi audio, flicker, clipping, frame drop, dan kontinuitas.

## Otomasi
GitHub Actions memvalidasi struktur dan berkas teks. Workflow ini bukan mesin render 3D. Render memerlukan Blender/runner yang sesuai atau layanan produksi eksternal, beserta konfigurasi dan kredensial aman.
