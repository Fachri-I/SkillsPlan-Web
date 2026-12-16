# Skill Registry

Snapshot sources: the top entry of each skill's `CHANGELOG.md` in the claude-skills-website repo (https://github.com/Fachri-I/claude-skills-website, read 2026-12-08), cross-checked with `README.md` at commit `7f5620f`.

The README table disagrees with the changelogs for two skills: README says design-direction-builder 1.3.0 and design-plan-builder 1.0.0, while the changelogs say 1.0.0 and 1.3.0. The repo's `AGENTS.md` makes the changelog the source of truth, so the versions below follow the changelogs. The README rows need correcting by the maintainer.

design-plan-builder 1.5.0 (execution card on every task, new task types, Deploy phase, anti-slop rules in `AGENTS.md`), api-contract-builder 1.1.0 (mock-to-real parity), e2e-test-builder 1.1.0 (production-like smoke and visual evidence) and dev-handoff-builder 1.0.0 were prepared on 2026-12-16. Their rows are valid once those releases are pushed; until then use the versions in the repo changelogs.

## Registered skills

| Skill folder | Version | One-line purpose | Main output files | Output language rule |
|---|---|---|---|---|
| `prd-builder` | 1.0.0 | Builds a PRD from scratch through a phased interview | `PRD_<project>.md` (+ optional supporting .md) | User's language (default Indonesian) |
| `techstack-recommender` | 1.0.0 | Reads the PRD, recommends a tech stack in plain language | `techstack.md` | Indonesian; each technical term explained once |
| `design-direction-builder` | 1.0.0 | Three structurally different design directions, mockups, locks one into an official-format DESIGN.md | `design-direction.md`, `mockup-arah-a/b/c.html`, `DESIGN.md`, optional `RESTORE_POINT.md` | Document Indonesian; DESIGN.md English; mockup text follows the product |
| `database-builder` | 1.0.0 | Database design from PRD and techstack: entities, ERD, tables, security, seed, migration order | `database.md` | Indonesian by default, follows user if English; table and column names English |
| `api-contract-builder` | 1.1.0 | API contract plus UI-first mock strategy | `API_CONTRACT_<project>.md` (`openapi.yaml` only on request) | Indonesian by default, follows user if English |
| `design-plan-builder` | 1.5.0 | UI/UX, Frontend, Backend plans, mockups, task.md, security.md, AGENTS.md | `DESIGN_PLAN_<project>.md`, `UIUX_<project>.md`, `FRONTEND_<project>.md`, `BACKEND_<project>.md`, `security.md`, `task.md`, `AGENTS.md`, `mockups/` | Indonesian by default, follows user if English |
| `stitch-design-builder` | 2.0.0 | Turns a UI/UX plan, old prompts or reference images into a consistent Google Stitch package | `00-konsistensi-aset-style.md`, `01-design-audit.md`, `02-stitch-prompt-<peran>.md`, `DESIGN.md`, optional `html/`, optional `RESTORE_POINT.md` | Notes Indonesian; prompts and DESIGN.md English; UI text follows the product |
| `architecture-diagram-builder` | 1.0.0 | Prepares sourced spec and prompts for Archify so humans can read the architecture | `ARCHITECTURE_<project>.md`, `archify-prompts.md`, `diagrams/*.html` | Follows user (default Indonesian) |
| `e2e-test-builder` | 1.1.0 | Local E2E test plan, Playwright files, run-environment and port advice | `TEST-PLAN.md`, `RUN-ENV.md`, `tests/e2e/**`, `RUN-E2E.md`, `TEST-REPORT.md` template | Follows user's input language |
| `dev-handoff-builder` | 1.0.0 | Build-phase loop between a chat model and a coding agent on free-tier models: onboarding and conflict scan, batch plan, one self-contained prompt per task, fix prompts, decision cards, layered checkpoints, go-live checklist | `PROMPTS_<project>_<batch>.md`, `STATE.md` | Agent prompts in English; text to the user follows the user's language |

Repo rules that affect how skills are used (from the repo `AGENTS.md`): each skill is a self-contained folder under `skills/<name>/` with `SKILL.md` and `CHANGELOG.md`; versions are SemVer per skill; the zip for each skill is built with `python scripts/build.py <name>` (or `--all`) and uploaded by the user to each Claude account.

## Not in the registry (do not route)

- A plan-validator or design-validator skill: plan-validator exists in the repo under `plugins/plan-validator` (outside `skills/`, no changelog) and is not in this registry. Do not route to it until it is added to the registry.
- Any other personal skill outside the repo (instructor or senior-developer skills, for example): out of scope.

## Staleness check

1. If the repo is reachable, read each `skills/<name>/CHANGELOG.md` top entry and compare it with the Version column. Also compare the README table with the changelogs and report any mismatch.
2. Any mismatch: tell the user which skill changed and that routing details for it may be outdated. Offer to refresh the registry and the affected card in `skill-flows.md`.
3. If a skill folder exists in the repo but is missing here, it is a new skill: tell the user and add it before routing to it.
4. If the repo is not reachable, state "registry snapshot as of the versions above" once and continue.
