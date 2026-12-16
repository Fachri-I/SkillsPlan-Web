# Chain conventions (what "correct" means)

Derived from the skills in claude-skills-website. If a project's own documents declare something different on purpose, judge against what they declare and note the deviation as INFO.

## Contents
1. Artifacts
2. ID schemes
3. Status, version, markers (bilingual)
4. Source-of-truth order in AGENTS.md
5. task.md rules
6. Cross-document identity rules

## 1. Artifacts

| Artifact | Producer skill | Required for |
|---|---|---|
| `PRD_<project>.md` | prd-builder | everything (required) |
| `techstack.md` | techstack-recommender | everything (required) |
| `design-direction.md`, mockup per direction, `DESIGN.md` | design-direction-builder | visual tokens when no design exists |
| `00-konsistensi-aset-style.md`, `01-design-audit.md`, `02-stitch-prompt-<role>.md`, `DESIGN.md` | stitch-design-builder | Stitch-based design |
| Design folder (default `docs/Stitch-design/*.html`) | Google Stitch | source of truth for UI |
| `database.md` | database-builder | schema (single source) |
| `API_CONTRACT_<project>.md` | api-contract-builder | endpoints, mock strategy |
| `DESIGN_PLAN_<project>.md`, `UIUX_`, `FRONTEND_`, `BACKEND_`, `security.md`, `AGENTS.md`, `task.md`, `mockups/` | design-plan-builder | build plan |
| `TEST-PLAN.md`, `RUN-ENV.md`, specs, `TEST-REPORT.md` | e2e-test-builder | verification |
| `RESTORE_POINT.md` | several | resuming work |
| `STATE.md`, `PROMPTS_<project>_<batch>.md` | dev-handoff-builder | build-phase checkpoint and per-task prompts (not planning documents; do not validate their content against the plan, only their consistency with it) |

## 2. ID schemes
`F-xx` feature, `P-xx` page, `E-xx` endpoint, `ENT-xx` entity, `S-xx` security rule, `T-xx` task, `V-xxx` validation finding (this skill). Defined once: F and P in DESIGN_PLAN (F may start in PRD), E in API_CONTRACT, ENT in database.md, S in security.md, T in task.md. Everything else only references them.

## 3. Status, version, markers
- Status values: `DRAFT` < `DISETUJUI` (approved) < `TERKUNCI` (locked). English equivalents `APPROVED`, `LOCKED`. A downstream document must not outrank its upstream (contract must not be locked while database.md is draft).
- Version: MAJOR.MINOR.PATCH on database.md and API_CONTRACT (PATCH text, MINOR compatible additions, MAJOR breaking).
- Open-item markers: `[PERLU KONFIRMASI]`, `[NEEDS CONFIRMATION]`, `TANPA SUMBER` (page without design source). Any left in a document marked DISETUJUI/TERKUNCI is a finding.
- Placeholders that must not survive: `TODO`, `TBD`, `<project>`, `{{...}}`, `lorem ipsum`.

## 4. Source-of-truth order in AGENTS.md
1. design folder HTML, 2. `DESIGN.md`, 3. `database.md`, 4. `API_CONTRACT_<project>.md` (immediately after database.md), 5. `DESIGN_PLAN_<project>.md`, 6. `task.md`, 7. `security.md`. Without database.md, item 3 points to the schema section of BACKEND. All referenced paths must exist at the project root layout (plan files are moved to root when building).

## 5. task.md rules
- Tags: `[UI]`, `[DB]`, `[BE]`, `[MOCK]`, and from design-plan-builder 1.5.0 also `[FND]`, `[INT]`, `[TEST]`, `[SEC]`, `[DEP]`. Summary table columns: `ID | Phase | Task | Role | Status | Depends on`. Status: Belum / Sedang dikerjakan / Review / Selesai / Terblokir.
- Phase order, standard mode: Foundation → Database → Backend/API → UI per page → Integration → Testing and security. UI-first mode: Foundation → Mock → UI per page → Database → Backend → Integration (replace mock) → Testing and security.
- Each UI task: DESIGN SOURCE (`SUMBER DESAIN`) file, method PORT not redesign, motion line, data/API, conformance checklist, completion proof. One UI task per page P-xx.
- Each DB task cites `database.md` (locked, do not change schema). Each BE/MOCK task cites the API contract (and S-xx).
- From design-plan-builder 1.5.0 every task block also has an execution card: `Baca`, `Lingkup`, `Verifikasi`, `Tingkat`, `Paralel`. The summary table keeps the same columns. Older projects without the card are INFO or MINOR, not a failure.
- One task = one page or one small module. A "Riwayat perubahan" section exists. Only the user moves Review → Selesai.

## 6. Cross-document identity rules
- Design tokens (names and values, including motion tokens) identical across DESIGN.md, UIUX, `mockups/styles.css`, FRONTEND.
- Contract content lives only in API_CONTRACT; DESIGN_PLAN says "see API_CONTRACT"; FRONTEND/BACKEND reference `E-xx`.
- Schema lives only in database.md; BACKEND says "Skema: lihat database.md".
- Libraries (including motion libraries) appear only if listed in techstack.md.
- One term, one name (glossary in DESIGN_PLAN).
