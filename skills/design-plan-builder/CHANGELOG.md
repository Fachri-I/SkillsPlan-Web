# Changelog — design-plan-builder

Versi mengikuti SemVer (MAJOR.MINOR.PATCH). Entri terbaru ada di paling atas.

## [1.6.0] - 2026-12-29

### Added
- Setelah tokens dikunci, `DESIGN.md` ditulis dari token `UIUX_<project>.md` bila belum ada (dulu dapat berasal dari design-direction-builder).

### Removed
- Rujukan ke design-direction-builder.

## [1.5.0] - 2026-12-16

### Added
- Kartu eksekusi di setiap blok tugas: `Baca`, `Lingkup`, `Verifikasi`, `Tingkat` (L, M, H), `Paralel`. Tabel ringkasan tidak berubah kolomnya.
- Jenis blok tugas baru: `[FND]`, `[INT]`, `[TEST]`, `[SEC]`, `[DEP]`.
- Fase G Deploy dan go-live sebagai fase terakhir pada mode standar maupun UI-first.
- `AGENTS.md`: aturan antislop, format laporan saat berhenti, dan aturan bahwa perubahan rancangan dilaporkan, bukan ditulis sebagai dokumen delta. Langkah kerja per tugas menerima prompt tugas.
- Aturan perubahan di tengah pengerjaan: perbarui dokumen utama lewat skill pemiliknya, buka ulang tugas Selesai yang terdampak, perubahan gaya global dikerjakan token dulu.
- Pengecekan konsistensi dan daftar periksa menambah kartu eksekusi, grup paralel, dan fase Deploy.
- Rujukan ke skill `dev-handoff-builder` untuk tahap pengerjaan dengan agen.

## [1.4.0] - 2026-12-09

### Added
- Input opsional `API_CONTRACT_<project>.md` (dari api-contract-builder) di Fase 0: versi, status, dan mode kerja (UI-first atau standar) dicatat; status `DRAFT` ditanyakan ke user sebelum lanjut.
- Fase 3 bercabang: bila kontrak ada, kontrak tidak disusun ulang, bagian "Kontrak API" hanya berisi rujukan, kecocokan dengan peta halaman diperiksa dan selisihnya dilaporkan, perubahan kontrak diarahkan ke api-contract-builder.
- `task.md`: bila kontrak ada, blok tugas `[MOCK]` dan `[BE]` dari kontrak dipakai apa adanya dan urutan fase mengikuti mode kerja. Mode UI-first (Fondasi, Mock, UI per halaman, Database, Backend, Integrasi, Testing dan keamanan) mengubah urutan wajib, sehingga perubahan urutan harus disetujui user lebih dulu.
- `AGENTS.md`: butir sumber kebenaran baru `API_CONTRACT_<project>.md` tepat setelah `database.md`, dan bagian "Aturan API" (dilarang mengubah endpoint sendiri).
- Pemeriksaan konsistensi Fase 6 dan butir daftar periksa untuk ID `E-xx` yang tidak ada di kontrak, endpoint yang tidak dirujuk, dan bagian Kontrak API yang memuat isi kontrak.

### Changed
- Pemeriksaan "urutan tugas yang melanggar database-first" mengecualikan urutan UI-first yang sudah disetujui user.
- Pengecualian tugas UI yang boleh mendahului Backend kini mencakup mock dari kontrak API, selain data statis.
- Penomoran butir sumber kebenaran di template `AGENTS.md` bergeser (DESIGN_PLAN jadi 5, task.md jadi 6, security.md jadi 7). Tanpa kontrak, butir 4 dan "Aturan API" dihapus.

## [1.3.0] - 2026-11-26

### Added
- `AGENTS.md` sebagai keluaran baru (Fase 5): aturan wajib agen coding yang dibaca otomatis tiap sesi. Memuat urutan sumber kebenaran, cara kerja satu tugas per sesi, aturan UI "PORT, bukan desain ulang", aturan database terkunci, dan aturan gerak.
- Format `task.md` baru: tabel ringkasan plus blok detail per tugas (UI, Database, Backend). Tugas UI memuat `SUMBER DESAIN` (path file HTML), metode PORT, rujukan gerak, dan checklist kesesuaian.
- Urutan fase tugas wajib database-first: Fondasi, Database, Backend/API, UI per halaman, Integrasi, Testing dan keamanan.
- Fase 0 menanyakan folder desain (default `docs/Stitch-design/`) dan `database.md`, lalu membuat Peta Desain yang memasangkan tiap halaman P-xx dengan satu file HTML sumber.
- Pemeriksaan konsistensi Fase 6 dan butir daftar periksa baru: tugas UI tanpa sumber desain atau checklist, tugas DB/BE tanpa rujukan, urutan yang melanggar database-first, dan `AGENTS.md` yang hilang atau path-nya tidak cocok.

### Changed
- Peta halaman di Shared Contract kini punya kolom "File desain sumber".
- `BACKEND_<project>.md` item 3: bila `database.md` ada, skema dirujuk dan dikunci, tidak didefinisikan ulang.
- Tahap mockup hanya untuk halaman yang belum punya file desain sumber; halaman yang sudah punya sumber tidak didesain ulang.
- Format `task.md` menggantikan tabel satu baris per tugas; mode pembaruan (tidak menimpa status) tetap berlaku.

## [1.2.0] - 2026-11-26

### Added
- Spesifikasi gerak dan interaksi di `UIUX_<project>.md` (item 9): tingkat gerak dan alasannya, token gerak, tabel efek per halaman (pemicu, efek, token, library, fallback `prefers-reduced-motion`), dan kebijakan smooth scroll.
- Bagian "Animasi dan gerak" di `FRONTEND_<project>.md` (item 11): library terpilih, impor modular, konstanta token gerak, pembungkus, pembersihan, lazy loading, reduced-motion terpusat, dan anggaran kinerja.
- Referensi baru `references/motion.md`: tingkat gerak 1 sampai 3, pemilihan CSS, Motion, GSAP, dan Lenis, aturan kinerja dan aksesibilitas, serta format spesifikasi.
- Pertanyaan tingkat gerak bila tidak ada `DESIGN.md`; `DESIGN.md` dari design-direction-builder dibaca sebagai input opsional di Fase 0.
- Pemeriksaan konsistensi Fase 6 dan satu butir daftar periksa: library gerak harus tercantum di `techstack.md`, setiap efek punya fallback reduced-motion, token gerak identik antar file.
- Aturan mockup: gerak hanya didekati dengan CSS, tanpa memuat library gerak.

### Changed
- Design tokens di UI/UX kini mencakup token gerak (durasi dan easing) dan ikut dikunci ke Shared Contract.
- Item "Konvensi kode, linting, dan testing" di `FRONTEND_<project>.md` bergeser dari nomor 11 ke 12.

## [1.1.0] - 2026-11-26

### Added
- Mockup kini dibuat dalam dua tahap. Tahap 1: pratinjau selalu ditampilkan lebih dulu sebagai artifact di chat (satu halaman mandiri dengan CSS di dalamnya, navigasi antar halaman, revisi pada artifact yang sama). Tahap 2: setelah user menyetujui, artifact diubah menjadi berkas HTML untuk setiap halaman lengkap dengan `styles.css` bersama dan `index.html`.
- Aturan persetujuan eksplisit sebelum Tahap 2, batas cakupan pratinjau (maksimal enam halaman kunci bila halaman banyak), pemeriksaan sebelum menyerahkan, dan dua butir baru di daftar periksa.

### Changed
- Tokens dikunci ke Shared Contract setelah mockup disetujui (sebelumnya setelah tokens disetujui). Revisi mockup yang mengubah token atau halaman disinkronkan ke `UIUX_<project>.md`.
- Aturan mockup HTML dipecah menjadi Tahap 1, Tahap 2, dan aturan yang berlaku untuk kedua tahap.

## [1.0.0] - 2026-11-24

### Added
- Impor awal ke repositori. Isi sama dengan versi yang terpasang di akun Claude saat ini.
