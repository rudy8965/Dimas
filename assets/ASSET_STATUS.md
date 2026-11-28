# Asset Status

Status awal repositori. Folder ini adalah struktur kerja; aset final belum diunggah.

| Asset | Required deliverable | Status |
|---|---|---|
| Dimas | procedural blockout model, starter rig, locomotion action clips | Blockout tersedia; facial rig, final textures, polish belum selesai |
| Family | Budi, Sri, Dina, Raka models and rigs | Raka blockout + rig tersedia; Budi, Sri final, Dina belum dibuat |
| Friends | Bimo, Reno, Nisa, Doni models and rigs | Belum dibuat |
| Supporting cast | school/neighborhood character models | Ibu Sri dan Bu Tini blockout + rig tersedia; karakter lain belum dibuat |
| Environments | house, school, warung, post, park, street | Lima set blockout + street blockout tersedia; field dan final detail belum dibuat |
| Animation library | locomotion, acting, interaction clips | Belum dibuat |
| Audio | narrator, dialogue, ambience, foley, licensed music | Belum dibuat |
| Episode renders | Shorts 9:16 and long-form 16:9 | Shot manifests + CI preview; MP4 final harus dijalankan melalui workflow render-episode |
| Thumbnails | per-episode thumbnail exports | Generator otomatis tersedia; hasil dibuat setelah full render |

Update status only when actual files are committed or stored in an identified external asset store. Use Git LFS or external object storage for large binary assets.

## Episode 02 — Uang Jajan yang Hilang

- [x] Blockout tas sekolah dengan saku depan dan penutup.
- [x] Blockout dompet dan tiga lembar uang.
- [x] Blockout tiga buku sekolah dan bola mainan kecil.
- [ ] Model final bertekstur, UV, material produksi, dan pemeriksaan skala.
- [ ] Model/rig karakter pendukung Raka, Ibu Sri, Reno, dan Bu Tini.
- [x] Properti dapat dipilih per shot melalui manifest dan dipindahkan ke set lokasi aktif.\n- [ ] Komposisi properti diverifikasi lewat full render artistik.

Aset di atas dibuat sebagai geometri blockout procedural di koleksi `PROPS_EP002_UANG_JAJAN`; belum merupakan aset final siap tayang.

## Supporting character rigs — blockout

- [x] Raka: independent armature, rigid-weighted body meshes, idle and walk-blockout actions.
- [x] Ibu Sri: independent armature, rigid-weighted body meshes, idle and walk-blockout actions.
- [x] Bu Tini: independent armature, rigid-weighted body meshes, idle and walk-blockout actions.
- [x] Each supporting character is isolated in its own Blender collection for visibility control.
- [ ] Refine age/body proportions, clothing silhouettes, facial expressions, and material details.
- [ ] Add facial controls and lip-sync controls.
- [x] Integrate per-character idle blocking actions into EP002 shot manifests and renderer.\n- [ ] Add per-character acting, gestures, facial expressions, and lip-sync.

These are procedural 3D blockout rigs, not final production-ready character models. Their independent animation clips are available in the generated Blender scene.
