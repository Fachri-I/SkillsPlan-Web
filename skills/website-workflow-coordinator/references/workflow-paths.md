# Workflow Paths

Stage detection, path recipes, skip rules, change impact, hand-off checklists, and known gaps. Based on the registry snapshot in `skill-registry.md`.

## 1. Stage detection

Map the files the user attached (or names in pasted text) to project state.

| File or folder found | Means |
|---|---|
| `PRD_<project>.md` | Stage 1 done (prd-builder). Check for open assumptions and "Open Questions" |
| `techstack.md` | Stage 2 done |
| `design-direction.md`, `mockup-arah-*.html` | Design direction explored; a `DESIGN.md` exists only if a direction was chosen |
| `DESIGN.md` with a `Dial:` line | Authored by design-direction-builder |
| `DESIGN.md` without it, plus `00-konsistensi-aset-style.md`, `01-design-audit.md`, `02-stitch-prompt-*.md` | Authored or completed by stitch-design-builder; Stitch package ready |
| `docs/Stitch-design/*.html` (or another design folder) | Screens already designed in Stitch; design-plan-builder should not redesign them |
| `database.md` | Stage 4 done; read its status line: `DRAFT`, `DISETUJUI`, `TERKUNCI` |
| `API_CONTRACT_<project>.md` | Stage 5 done; read its status line and mode (UI-first or standard) |
| `DESIGN_PLAN_<project>.md`, `UIUX_`, `FRONTEND_`, `BACKEND_<project>.md`, `security.md`, `task.md`, `AGENTS.md`, `mockups/` | Stage 6 done or in progress; read `task.md` statuses (`Belum`, `Sedang dikerjakan`, `Review`, `Selesai`, `Terblokir`) to see build progress |
| `ARCHITECTURE_<project>.md`, `archify-prompts.md`, `diagrams/` | Architecture diagram stage done (humans only) |
| `TEST-PLAN.md`, `RUN-ENV.md`, `tests/e2e/`, `RUN-E2E.md`, `TEST-REPORT.md` | E2E stage prepared; `TEST-REPORT.md` filled means tests were really executed |
| `WORKFLOW_<project>.md` | A coordinator tracker; trust it for decisions, but verify against the files |
| `STATE.md` | Build stage run with dev-handoff-builder; read its position, locked decisions and open items, and verify against `task.md` |
| `PROMPTS_<project>_<batch>.md` | Prompts of one build batch already written; check `task.md` statuses to see how far the batch got |

Two skills write `DESIGN.md`. If it exists, never ask for a new one; route to the skill that will complete or consume it.

When files disagree with the user's message (for example the user says the schema is locked but `database.md` says `DRAFT`), report the disagreement and trust the file's status until the user confirms otherwise.

## 2. Path recipes

Pick one, adapt, and state what is skipped. Parentheses mean optional.

### A. New project, backend-first (standard)

prd-builder → techstack-recommender → (design-direction-builder) → database-builder → api-contract-builder (standard mode) → (stitch-design-builder) → design-plan-builder → build by coding agent → (architecture-diagram-builder) → e2e-test-builder.

Task order in `task.md`: Fondasi → Database → Backend → UI per halaman → Integrasi → Testing dan keamanan. This matches design-plan-builder's own order. Where Stitch fits relative to design-plan-builder follows path D.

### B. New project, UI-first with mock API

prd-builder → techstack-recommender → (design-direction-builder) → **database-builder (must reach TERKUNCI before the contract is approved)** → api-contract-builder (UI-first mode) → (stitch-design-builder) → design-plan-builder → build → (architecture-diagram-builder) → e2e-test-builder.

Task order: Fondasi → Mock → UI per halaman → Database → Backend → Integrasi (replace mock) → Testing dan keamanan. This differs from design-plan-builder's default order. api-contract-builder says to propose the reorder when `task.md` exists and wait for approval, so tell the user the reorder will be needed and who approves it.

### C. Design already exists (Stitch export or reference screens)

Skip design-direction-builder and, if the screens are final, stitch-design-builder. Run design-plan-builder with the design folder path so it builds the Design Map from existing HTML and only mocks pages that have no source.

### D. Design source decision: Stitch-first or plan-first

Applies when no final design exists. Decision rule set by the user: **if the PRD is sufficient to represent the design in Stitch, design in Stitch right after the PRD is locked; if not, run design-plan-builder first.** The coordinator assesses; the user decides.

**PRD sufficiency check (for Stitch).** Mark each item yes, partly, or no, citing where it is in the PRD.

1. Screen inventory: the PRD lists pages or screens, or every feature maps unambiguously to a screen, per user role.
2. Per core screen: purpose, main content or data shown, and primary actions.
3. Roles: who sees which screens, and role-specific limits.
4. Key flows: how users move between screens; important states (empty, error, loading) if they affect the layout.
5. Platform and UI language: web desktop, mobile, or both, and the interface language.
6. Visual intent: mood, brand, colors, or a reference, or an existing `DESIGN.md`.

Verdict:

- **Sufficient:** items 1, 2, 3 and 5 are yes, and item 6 is yes or can be settled by `DESIGN.md`. Route D1.
- **Visual intent only missing (item 6):** run design-direction-builder to get `DESIGN.md`, then route D1.
- **Not sufficient:** item 1 or item 2 is no or mostly partly. Route D2, because design-plan-builder derives the feature list, page map, and per-page UI/UX that the PRD lacks.

Say which items are missing and let the user choose. If no PRD is attached, ask for it before giving a verdict.

**Route D1 (PRD sufficient, Stitch-first):** prd-builder → techstack-recommender → (design-direction-builder) → Stitch screens → database-builder → api-contract-builder → design-plan-builder (Design Map from the Stitch export) → build.

- Stitch screens: the user builds them in Google Stitch. stitch-design-builder can prepare the package, but its documented inputs do not include a PRD alone. Attaching the PRD plus `DESIGN.md` is not a documented path; the skill reads all attachments and records assumptions in its audit, so tell the user this is an untested use and ask whether to try it or to write the Stitch prompts by hand.
- Doing Stitch before database-builder and api-contract-builder helps: both read the design folder for the data and form fields each page shows.

**Route D2 (PRD not sufficient, plan-first):** prd-builder → techstack-recommender → (design-direction-builder) → design-plan-builder (first run: feature list, page map, UI/UX, mockups) → stitch-design-builder (UI/UX plan as input) → user builds screens in Stitch → database-builder → api-contract-builder → design-plan-builder again in update mode (attach the Stitch export for `SUMBER DESAIN`, `database.md`, and the contract; contract integration needs design-plan-builder 1.4.0 or later) → build.

- design-plan-builder's mockup stage is part of its flow. If the user wants to go to Stitch right after the UI/UX document and skip its mockups, confirm that explicitly with the user before telling them to skip it.
- On the first run `database.md` and the contract do not exist yet (both are optional inputs); the second run merges them without overwriting existing `task.md` statuses.

**Plan-only route (no Stitch):** design-plan-builder designs its own mockups (artifact first, then per-page HTML). Use this when the user does not want Stitch. Never use both Stitch and plan mockups as the source of truth for the same page.

### E. Small project, course assignment, quick MVP

Shortest consistent chain: prd-builder → techstack-recommender → design-plan-builder. Add database-builder when the schema matters (graded schema, many tables); add api-contract-builder only if frontend and backend are built separately or UI-first is wanted. See skip rules for the cost of each omission.

### F. Existing running project without documents

Only two skills accept code or repo as input: architecture-diagram-builder (README, folder structure, code, sources marked "dari kode") and e2e-test-builder (repo structure). Every other stage needs a PRD and techstack first; if the user wants the full chain, start at prd-builder and treat the repo as source material.

### G. Change request on an existing project

Use the change impact map below.

### H. Build phase with a chat model and a coding agent (free-tier friendly)

After design-plan-builder: dev-handoff-builder, batch by batch. Typical batches follow the mode: UI-first = Foundation + Mock → UI → Database + Backend → Integration → Test and security → Deploy; standard = Foundation → Database → Backend → UI → Integration → Test and security → Deploy. The user may name their own batch, for example "finish the frontend first".

Loop per batch: batch plan, one prompt per task, the agent works in a fresh session per task, the user verifies, fix or decision prompts as needed, then a `STATE.md` checkpoint before the next batch. Run security-auditor and e2e-test-builder against a production-like configuration before the Deploy batch. For a change in the middle of the build, use the change impact map, then dev-handoff-builder step 6 to reopen the affected tasks.

## 3. Skip rules and their cost

| Skippable | Allowed when | Cost of skipping |
|---|---|---|
| techstack-recommender | PRD already contains a confirmed stack | Stack is not validated; later skills ask about missing stack details |
| design-direction-builder | A design reference or Stitch export exists, or a valid `DESIGN.md` exists | None |
| database-builder | Tiny project; schema may be defined inside `BACKEND_<project>.md` (design-plan-builder supports this) | No single locked schema source; no `ENT-xx` traceability; harder UI-first |
| api-contract-builder | Standard mode on a small project; design-plan-builder derives the contract in its phase 3 | No mock strategy, no `[MOCK]` tasks, weaker field-to-column mapping |
| stitch-design-builder | The user is not using Google Stitch | None |
| architecture-diagram-builder | No audience needs diagrams | None |
| e2e-test-builder | Not needed yet | No automated end-to-end checks; it can be added once code runs |
| Gates inside a skill | Never skip on the coordinator's authority | Skills allow the user to say "just finish"; only the user can say it |

## 4. Change impact map

A change belongs to the skill that owns the document. Re-run that skill in its update mode first, then the downstream ones in order. Always name the documents that become stale.

| What changed | Re-run, in order | Notes |
|---|---|---|
| Feature added, removed, or reprioritized in the PRD | prd-builder (revise PRD) → techstack-recommender if stack signals changed → database-builder (update) → api-contract-builder (update) → design-plan-builder (update: `F-xx`, `P-xx`, UI/UX, `task.md`) → stitch-design-builder for new screens → architecture-diagram-builder (regenerate) → e2e-test-builder (matrix and tests) | prd-builder has no documented update mode; revise with the existing PRD attached |
| Tech stack | techstack-recommender → database-builder (DBMS, ORM) → api-contract-builder (API style, auth, mock tool) → design-plan-builder (`FRONTEND_`, `BACKEND_`) → architecture diagram → e2e `RUN-ENV.md` | |
| Database schema | database-builder (update; bumps schema version; breaking changes need a new migration) → api-contract-builder (field mapping) → design-plan-builder (`BACKEND_` reference, `[DB]` tasks) → architecture diagram → e2e db helpers and tests | `TERKUNCI` schema changes need explicit user approval |
| API contract | api-contract-builder (update; bumps version; update Mock column) → design-plan-builder (`FRONTEND_`, `BACKEND_`, `[BE]` tasks, cite `E-xx`) → e2e tests | |
| Design tokens or visual direction | design-direction-builder or stitch-design-builder (`DESIGN.md`) → design-plan-builder (`UIUX_`, tokens, mockups, UI tasks) → Stitch screens regenerated if used | Tokens are locked after mockup approval; changing them needs user approval |
| New pages | design-plan-builder (page map and UI/UX) → stitch-design-builder if Stitch is used → api-contract-builder (new endpoints) → database-builder if new data | |
| Security rules | design-plan-builder (`security.md`, never overwritten without approval) → e2e access-control specs | |
| A rule, schema or visual style changes after building started | The owning skill in update mode (never a delta document beside the canonical one) → plan-validator in change-request mode (when installed) → dev-handoff-builder step 6: reopen affected tasks, regenerate their prompts, style changes token-first | Finished tasks touched by the change return to `task.md` with a reason |

## 5. Hand-off checklists

For each transition, tell the user which files to attach and which decisions to restate. Skills read attached files; they do not read this coordinator's notes.

| Next skill | Attach | Restate (so it is not re-asked) |
|---|---|---|
| techstack-recommender | `PRD_<project>.md` | hosting budget (free or paid), who builds and experience level, expected users |
| design-direction-builder | PRD, `techstack.md`, any references or links | taste preferences, anti-references, two key screens |
| database-builder | PRD, `techstack.md`, `DESIGN_PLAN_<project>.md` or page map if present, design folder if present | DBMS and ORM, ID strategy, soft delete and audit policy |
| api-contract-builder | PRD, `techstack.md`, `database.md` (with its status), page map, design folder | working mode (UI-first or standard), API style, auth, mock tool |
| design-plan-builder | PRD, `techstack.md`, `DESIGN.md`, design folder path, `database.md`, `API_CONTRACT_<project>.md`, existing `task.md` and `security.md` | design source, motion level, whether UI-first order was chosen |
| stitch-design-builder | `UIUX_<project>.md` or old prompts or `DESIGN.md` or reference images | roles, which prompts were already done, which old ticks to ignore |
| architecture-diagram-builder | PRD, `techstack.md`, `database.md`, `BACKEND_`, `DESIGN_PLAN_` | diagram types, reader, key sequence scenario |
| e2e-test-builder | PRD, design plan page list, `database.md`, `techstack.md`, `AGENTS.md` or `task.md`, or repo | run commands, ports in use, test database strategy, roles and test accounts, external services |
| dev-handoff-builder | `AGENTS.md`, `task.md`, `STATE.md` if it exists, and the documents the next batch cites (`techstack.md`, `database.md`, `API_CONTRACT_<project>.md`, `DESIGN.md`, design folder, `security.md`) | coding agent in use, model roster and limits, which batch is next, decisions already taken |

Build stage: preferred route is dev-handoff-builder (path H). Without it, give the coding agent the project root containing `AGENTS.md`, `task.md`, `DESIGN.md`, the design folder, `database.md`, `API_CONTRACT_<project>.md`, `DESIGN_PLAN_<project>.md`, and `security.md`. The architecture diagram is not part of that bundle.

## 6. Known gaps and open ambiguities (snapshot)

Report these to the user when they matter; do not silently work around them.

1. **Contract integration needs design-plan-builder 1.4.0 or later.** Older versions derive their own contract and ignore `API_CONTRACT_<project>.md`. Check which version the user has installed before routing a project that has a contract.
2. **Task order conflict in UI-first mode.** design-plan-builder's default order is Fondasi → Database → Backend → UI; UI-first needs Fondasi → Mock → UI → Database → Backend. From 1.4.0 the skill asks the user to approve the reorder; before that it had no rule for it.
3. **Stitch input caveat.** stitch-design-builder lists a UI/UX plan, old prompts or `DESIGN.md`, or reference images as inputs, not a PRD alone (see path D).
4. **`DESIGN.md` has two authors.** design-direction-builder creates it; stitch-design-builder preserves and completes it.
5. **prd-builder's supporting-file offer overlaps** with later skills (see its card).
6. **No validator in the registry.** Cross-document consistency is only checked inside each skill. plan-validator exists in `plugins/plan-validator` but is not in this registry; until it is, do not claim consistency was validated across documents.
7. **Language mix.** Most skills default to Indonesian outputs; stitch prompts and `DESIGN.md` are English. Mixed languages in one project are normal, not an error.
8. **README version table can drift from the changelogs** (it did for two skills at the snapshot). Trust the changelogs.
9. **Execution cards need design-plan-builder 1.5.0.** With an older `task.md`, dev-handoff-builder derives `Baca`, `Lingkup` and `Verifikasi` from the cited sources and tells the user, so `task.md` can be updated.
10. **security-auditor has no row or card here yet** although it is in the repo README (10th skill). Add it in a separate change when its card is written.
