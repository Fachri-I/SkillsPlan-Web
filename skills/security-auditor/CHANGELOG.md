# Changelog: security-auditor

## [1.1.0] - 2026-12-16

### Added
- Section "Pre-deploy runtime checks and fix-task format" in `SKILL.md`.
- `references/predeploy-runtime-checks.md`: checks PD-01 to PD-08 (browser-exposed secrets, environment variable types and scopes, security parameters under production limits, origin and CSRF rules, CORS, error and loading states, error logging, default or debug routes).

### Changed
- `SEC-xx` fix tasks now include the execution card (`Baca`, `Lingkup`, `Verifikasi`, `Tingkat`, `Paralel`) so each can be sent to a coding agent as one prompt.

## [1.0.0] - 2026-12-09

### Added
- Skill baru untuk mengaudit keamanan kode website/app hasil agen coding terhadap `security.md` (S-xx), `API_CONTRACT_<project>.md` (E-xx, matriks role), `database.md` (kolom pemilik data), `techstack.md`, `AGENTS.md`, dan `task.md`.
- Alur 8 langkah: scope dan mode, inventaris sumber, pemindaian mekanis, audit per lapisan (AU1 sampai AU12), pencocokan dengan rancangan, klasifikasi temuan, laporan, perbaikan opsional.
- Mode audit penuh dan inkremental (per halaman P-xx, modul, atau diff) agar bisa dipakai selama pembangunan.
- Mode baseline bila `security.md` tipis atau tidak ada: aturan S-xx usulan berstatus `PROPOSED` yang butuh persetujuan.
- Tugas perbaikan `SEC-xx` yang aman dijalankan model lemah dan paralel (daftar file, larangan sentuh, cek penerimaan, kelompok paralel).
- `RESTORE_POINT.md` kumulatif untuk melanjutkan di akun atau sesi lain.
- `references/audit-catalog.md` (12 lapisan pemeriksaan), `references/stack-notes.md` (Next.js, Node, Laravel, Django/FastAPI, Supabase/Firebase, ORM, auth, Docker, SPA), `references/report-template.md`.
- `scripts/scan_code.py`: pemindai petunjuk (stdlib saja, read-only, nilai secret disamarkan) termasuk peta port dan deteksi tabrakan port.

### Catatan
- Skill ini membaca kode; `plan-validator` memeriksa dokumen dan `e2e-test-builder` menguji perilaku aplikasi yang berjalan. Disarankan mendaftarkannya di skill koordinator di antara tahap build dan e2e.
