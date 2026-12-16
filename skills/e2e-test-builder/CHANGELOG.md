# Changelog: e2e-test-builder

## [1.1.0] - 2026-12-16

### Added
- Section "Production-like smoke, parity and visual evidence" in `SKILL.md`: `prod-like` run mode, parity specs (same cases against the mock and the real API), smoke journey, visual evidence at mobile and desktop widths, keyboard pass.
- `references/production-smoke-and-visual-evidence.md`: failure classes seen after replacing a mock with the real API and after deploy, rules, and a parity spec shape.
- `templates/specs/prod-smoke.spec.ts` and `templates/specs/visual-evidence.spec.ts`.

## [1.0.0] - 2026-12-04
### Added
- Skill baru: menyusun rencana dan file pengujian end-to-end lokal (UI, fitur, API, backend, database) untuk website di stack apa pun, berbasis Playwright.
- Rekomendasi lingkungan jalan: Docker Compose, mock API, campuran (backend dan database nyata, layanan eksternal di-mock), atau dev server dengan database lokal.
- Rekomendasi port khusus E2E dan skrip preflight (`templates/scripts/preflight.mjs`) untuk memeriksa port kosong dan identitas server sebelum tes atau pemeriksaan UI.
- Referensi: strategi database tes, verifikasi database, pola Playwright, matriks pengujian, port dan lingkungan.
- Template: konfigurasi Playwright, helper DB/auth/setup, docker-compose, env, TEST-PLAN, RUN-ENV, RUN-E2E, TEST-REPORT.
