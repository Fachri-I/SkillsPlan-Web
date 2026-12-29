# Report template

File: `VALIDATION_REPORT_<project>.md`. Write it in the user's language. Keep IDs, file names, tokens in English.

## Structure

```
# <Title: Validation Report> – <Project>
> Date · Scope · Mode (UI-first / standard) · Validator version: plan-validator

## 1. Verdict
Verdict: FAIL | PASS WITH WARNINGS | PASS
Ready for coding: YES | NO | CONDITIONAL (conditions)
Counts: BLOCKER n · MAJOR n · MINOR n · INFO n
Three most important issues (one line each)

## 2. Artifact inventory
| Artifact | Path | Status | Version | Notes |

## 3. Layer results
| Layer | Result (PASS/WARN/FAIL/NOT VALIDATED) | Findings | Reason if not validated |

## 4. Findings
(finding blocks sorted by severity, then layer; format in SKILL.md)

## 5. Traceability gaps
| Feature | Page | Endpoint | Table | Security rule | Task | Gap |

## 6. Fix plan (upstream first)
| Order | Finding IDs | Action | Owner skill | Needs user decision |

## 7. Questions for the user (if any)

## 8. Change since previous report (re-validation only)
Resolved · Still open · New · Regressed

## 9. Restore point (long runs or when requested)
```

## Label translations

| English | Indonesian |
|---|---|
| Validation Report | Laporan Validasi |
| Verdict | Putusan |
| Ready for coding | Siap dibangun |
| YES / NO / CONDITIONAL | YA / TIDAK / BERSYARAT |
| Artifact inventory | Inventaris dokumen |
| Layer results | Hasil per lapisan |
| Findings | Temuan |
| Where / Evidence / Impact / Fix / Owner | Lokasi / Bukti / Dampak / Perbaikan / Pemilik |
| Needs user decision | Perlu keputusan pengguna |
| Traceability gaps | Celah keterlacakan |
| Fix plan | Rencana perbaikan |
| Questions for the user | Pertanyaan untuk pengguna |
| Restore point | Titik pemulihan |
| Resolved / Still open / New / Regressed | Selesai / Masih terbuka / Baru / Memburuk |
| NOT VALIDATED | TIDAK DIVALIDASI |

For other languages translate the labels the same way and keep tokens in English.

## Fix routing

| Problem area | Owner skill (update mode) |
|---|---|
| Features, scope, roles, PRD gaps | prd-builder |
| Stack choice, missing library | techstack-recommender |
| Visual direction, DESIGN.md tokens | design-plan-builder (stitch-design-builder if Stitch is used) |
| Stitch prompts, audit, consistency files | stitch-design-builder |
| Tables, ERD, enums, ownership, seed | database-builder |
| Endpoints, response format, mock | api-contract-builder |
| UIUX/FRONTEND/BACKEND, security.md, AGENTS.md, task.md, mockups | design-plan-builder |
| Test coverage, run environment | e2e-test-builder |
