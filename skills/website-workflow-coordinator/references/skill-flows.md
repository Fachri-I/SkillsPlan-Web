# Skill Flows

One card per skill. Read only the card you need. Each card is a summary of that skill's own SKILL.md at the versions in `skill-registry.md`; the skill itself stays the authority once it runs.

Shared vocabulary across skills: `F-xx` features, `P-xx` pages, `E-xx` endpoints, `ENT-xx` entities, `S-xx` security rules, `T-xx` tasks. `[PERLU KONFIRMASI]` marks an open question that must be reported at the end. Document statuses are `DRAFT`, `DISETUJUI`, `TERKUNCI`. Several skills ask "one topic per turn, at most 3 to 5 questions" and accept "not sure, suggest" answers by recording an assumption.

---

## 1. prd-builder (1.0.0)

- **Trigger signals:** "make a PRD", "I have an app idea", "help plan a project", "define MVP scope", "project brief".
- **Hard needs:** none. Starts from the idea. Anything already said in the first message is extracted and not asked again.
- **How it works:** opening, then 7 interview phases, one phase per turn: (1) overview, (2) problem and users, (3) features and scope with must/should/could and out-of-scope, (4) flows and data, (5) non-functional, (6) tech stack with 2 to 3 reasoned options, (7) execution (team, timeline, budget, metrics, risks). Then a one-screen summary, then the PRD.
- **Gate:** the user confirms the summary before the PRD is written. "Not sure" answers become explicit assumptions in the PRD.
- **Produces:** `PRD_<project>.md` including a "Workflow Pembangunan" section (ordered work phases with deliverables and definition of done). Afterwards it offers supporting .md files.
- **Hands off to:** techstack-recommender (attach the PRD).
- **Update mode:** none described in its SKILL.md. To revise, re-run with the existing PRD attached.
- **Coordinator note:** its supporting-file offer (techstack, architecture, tasks) overlaps with later skills. Prefer techstack-recommender for `techstack.md`, design-plan-builder for `task.md`, and architecture-diagram-builder for architecture diagrams, so each document has one owner.

## 2. techstack-recommender (1.0.0)

- **Trigger signals:** "which tech stack", "what technology", "choose framework/hosting", user attaches a PRD.
- **Hard needs:** the PRD (from uploads or pasted). If the PRD already has a stack section, it is treated as the user's initial decision to validate, not replace.
- **How it works:** extracts needs from the PRD (platform, data type, special features, scale, SEO, security, team, budget), asks only what is missing (platform, expected users, free vs paid hosting which is mandatory, coding experience, special features, languages already known), recommends one main choice plus one alternative per component with trade-offs, explains starter templates by analogy when the user brings some.
- **Gate:** the user confirms a one-screen summary table, unless they ask to skip it (then assumptions are marked).
- **Produces:** `techstack.md` (summary, needs table, project profile, per-component recommendations, hosting and cost with upgrade path, risks, assumptions, next steps, glossary).
- **Hands off to:** design-direction-builder (if no design reference), database-builder, api-contract-builder, design-plan-builder. All of them read `techstack.md`.
- **Pitfall:** prices, free-tier limits, and versions change; it checks them by web search when available or flags them as unverified.

## 3. design-direction-builder (1.0.0)

- **Trigger signals:** "I do not know what design it should have", "give me design options", "moodboard", "visual looks flat or generic", no design reference exists yet.
- **Hard needs:** PRD and techstack (the only reason it stops before step 2).
- **How it works:** reads inputs and shows a 5 to 8 line summary; short taste interview (impression, density, light or dark, required or forbidden colors, anti-reference, three adjectives, one inspiration product, which two key screens to mock); formulates three structurally different directions (safe, balanced, bold) with a "Design Read" line and dials; builds one HTML mockup per direction with two key screens; scores each with an anti-generic rubric and contrast checks; recommends one.
- **Gate:** the user picks one direction, merges, or revises; at most two revision rounds, then it offers to lock the best direction. `DESIGN.md` is created only after the choice.
- **Produces:** `design-direction.md`, `mockup-arah-a.html`, `mockup-arah-b.html`, `mockup-arah-c.html`, `DESIGN.md` in the official Stitch format (token YAML plus standard sections, including a `Dial:` line and identity motif), optional `RESTORE_POINT.md`.
- **Hands off to:** design-plan-builder and stitch-design-builder (both take `DESIGN.md`).
- **Special cases:** if a `DESIGN.md` with a clear direction already exists, it does not create new directions and offers to complete the existing file. If the user says "whatever", it warns that the result risks being generic and marks everything as draft.
- **Boundary:** it is not a full design. It does not design every page; that belongs to design-plan-builder.

## 4. database-builder (1.0.0)

- **Trigger signals:** "design the database", "ERD", "table schema", "database.md", or when API contract or design plan need a locked schema.
- **Hard needs:** PRD and techstack (it stops and recommends the earlier skills if missing). Soft: feature and page map (`DESIGN_PLAN_<project>.md`, or a provisional F-xx list it derives and shows for approval), design folder, existing `database.md`, existing `API_CONTRACT_<project>.md`, `security.md`.
- **How it works (phases):** 0 input check; 1 basic decisions (DBMS and ORM, ID strategy, soft delete, audit, multi-tenant, time zone, currency); 2 entities (`ENT-xx` table approved before columns); 3 relations, normalization to 3NF, delete behavior per foreign key, Mermaid ERD; 4 table details (columns, constraints, indexes, enums with valid transitions); 5 data security (sensitive columns, ownership columns against IDOR, soft delete and audit, data access matrix, retention); 6 migration order, seed data, and `[DB]` task block for `task.md`; 7 traceability matrix and consistency checks.
- **Gates:** entity list approved before details; ERD and delete behavior approved; for more than about 12 tables, approval per module; status set only with explicit approval: `DRAFT`, `DISETUJUI`, `TERKUNCI` (backend may start).
- **Produces:** one file, `database.md` (ERD inside as Mermaid). No schema.sql, migrations, or ORM code; the coding agent creates those from `[DB]` tasks.
- **Update mode:** if `database.md` exists it is read first, impact is explained (tables, API endpoints, tasks), breaking changes are flagged, a new migration is planned instead of editing old ones, and the schema version is bumped (PATCH text, MINOR compatible additions, MAJOR breaking). It tells the user which other documents to refresh through other skills.
- **Hands off to:** api-contract-builder (maps API fields to columns), design-plan-builder (`BACKEND_` refers to `database.md` instead of redefining it; `AGENTS.md` forbids agents from changing the schema), architecture-diagram-builder (data flow, lifecycle).
- **Never overwrites** an existing `task.md`; proposes additional tasks.

## 5. api-contract-builder (1.1.0)

- **Trigger signals:** "API contract", "endpoint list", "request and response spec", "mock API", "frontend-first", "frontend and backend need the same reference".
- **Hard needs:** PRD and techstack. Strongly advised: `database.md`. Without it the user is warned about big revisions later; if the user insists, only an outline of entities and relations is used, every DB mapping is `[PERLU KONFIRMASI]`, and the contract cannot become `DISETUJUI` until the schema is locked. Soft: page map and F-xx, design folder, `security.md`.
- **How it works (phases):** 0 input check; 1 basic decisions: **working mode (UI-first with mock, or standard)**, API style and auth, mock tool; 2 conventions (naming, pagination, uniform success and error format, error codes, auth, roles, access matrix); 3 endpoint table `E-xx` approved before details; 4 endpoint details and shared schemas with API-field to DB-column mapping and sensitive-field exclusions; 5 mock strategy (tool, fixtures, `services/` data layer, scenarios success, empty, many, validation, unauthorized, not-found, server-error, slow) and `[MOCK]` and `[BE]` task blocks; 6 traceability and consistency checks.
- **Phase order it proposes:** UI-first = Fondasi → Mock → UI per halaman → Database → Backend → Integrasi → Testing dan keamanan. Standard = Fondasi → Database → Backend → UI per halaman → Integrasi → Testing dan keamanan.
- **Key rule:** UI-first requires `database.md` locked before the contract is approved.
- **Gates:** endpoint list approved before details; per module approval above about 20 endpoints; statuses `DRAFT`, `DISETUJUI`, `TERKUNCI` only with explicit approval.
- **Produces:** `API_CONTRACT_<project>.md`.
- **Update mode:** reads the existing contract, explains impact, updates endpoints, schemas, mock, and traceability together, bumps the contract version, updates the Mock column (`Belum`, `Ada`, `Diganti API asli`).
- **Integration expectation:** if design-plan-builder runs afterwards, the contract is its input; the design plan's "Kontrak API" section only references the contract, and `FRONTEND_` and `BACKEND_` cite `E-xx` instead of copying.
- **1.1.0 additions:** the mock must have the exact shape of the real API; template section 7.4 lists parity cases that run in every `[INT]` task; `[MOCK]` and `[BE]` blocks carry the execution card (`Baca`, `Lingkup`, `Verifikasi`, `Tingkat`, `Paralel`).
- **Never overwrites** an existing `task.md`; proposes added tasks and order changes for approval.

## 6. design-plan-builder (1.5.0)

- **Trigger signals:** "work plan", "blueprint", "design plan", "UI/UX plus frontend plus backend plan", "task.md", "security.md", "AGENTS.md", user mentions `PRD_<project>.md` and `techstack.md`.
- **Hard needs:** PRD and techstack (stops if missing). Needed if UI exists: the design folder (default `docs/Stitch-design/`, HTML per page plus `DESIGN.md`). Optional: `database.md`, `API_CONTRACT_<project>.md`, `DESIGN.md` from design-direction-builder, user-flow, brand guide, existing `task.md` and `security.md`.
- **How it works (phases):** 0 input check and a **Design Map** (each `P-xx` paired with one source HTML; pages without a source are marked `TANPA SUMBER` and reported); 1 Shared Contract (features `F-xx`, glossary, page map, tokens, API, traceability) with approval of feature list and page map; 2 UI/UX: first step is always asking for a design reference; builds `UIUX_<project>.md` including tokens, components, per-page specs, accessibility, motion spec; mockup in two stages (artifact preview first, per-page HTML with `styles.css` only after approval); tokens locked; 3 API contract: if `API_CONTRACT_<project>.md` exists it is only referenced (page-to-endpoint mismatches are reported, never fixed here; changes go through api-contract-builder); otherwise the contract is derived from features and pages; 4 `FRONTEND_` and `BACKEND_` plans; 5 `security.md` (rules `S-xx`), `task.md` (summary table plus detail blocks: UI tasks are PORT not redesign with SUMBER DESAIN and a conformity checklist, DB tasks cite `database.md`, BE tasks cite the contract) and `AGENTS.md`; 6 traceability matrix and consistency checks.
- **Task phase order it mandates:** A Fondasi, B Database, C Backend/API, D UI per halaman, E Integrasi, F Testing dan keamanan. UI may start on static data if the dependency is written down. When a contract exists, `[MOCK]` and `[BE]` task blocks come from the contract and the phase order follows its mode; the UI-first order (Fondasi → Mock → UI → Database → Backend → Integrasi → Testing dan keamanan) changes the mandatory order and needs the user's approval before `task.md` is written.
- **Gates:** features and page map approved; mockup artifact approved before HTML files; tokens locked after approval.
- **Produces:** `DESIGN_PLAN_<project>.md`, `UIUX_<project>.md`, `FRONTEND_<project>.md`, `BACKEND_<project>.md`, `AGENTS.md`, `task.md`, `security.md`, `mockups/` (index, `styles.css`, one HTML per page).
- **Update mode:** existing `task.md`, `security.md`, and `AGENTS.md` are updated and merged, never overwritten without approval. Statuses already in `task.md` are preserved.
- **Hands off to:** the coding agent (opencode) via `AGENTS.md` then `task.md`; optionally stitch-design-builder (UI/UX plan as input); architecture-diagram-builder; e2e-test-builder.
- **1.5.0 additions:** every task block has an execution card (`Baca`, `Lingkup`, `Verifikasi`, `Tingkat`, `Paralel`) while the summary table keeps its columns; new task tags `[FND]`, `[INT]`, `[TEST]`, `[SEC]`, `[DEP]`; a final phase G Deploy; `AGENTS.md` gains anti-slop rules, a report format and a rule that design changes are reported instead of written as delta documents; update mode ties mid-build changes to the owning skill and reopens affected finished tasks.
- **Version note:** contract integration exists from 1.4.0. With an older installed version (1.3.0 or lower) the skill derives its own contract and ignores `API_CONTRACT_<project>.md`; tell the user to update the skill first.

## 7. stitch-design-builder (2.0.0)

- **Trigger signals:** user attaches a design plan, wireframe, screenshot, mockup, old Stitch prompts, or `DESIGN.md` and wants it realized or made consistent in Google Stitch; mentions "Stitch prompt", "DESIGN.md", "design audit", "split prompts per role", "Tailwind HTML from this design".
- **Hard needs:** at least one input file. It reads all attachments first. If none or unreadable, it asks (the only reason to stop). If inputs are incomplete (no colors, fonts, platform), it assumes and records the assumptions in the audit instead of asking.
- **How it works:** 1 input check and source-of-truth decision (multiple versions get a role table; plan text wins explicit decisions, images win visual style; an existing official-format `DESIGN.md` is preserved and completed); 2 roles and screen split; 3 audit first (all tokens decided there); 4 derive `DESIGN.md`, then consistency file and Global Prompt, then per-role prompts, then HTML only if requested; 5 build through placeholders with `build.py`, check with `check.py` and `lint_design.py`; 6 save and summarize.
- **Produces:** `00-konsistensi-aset-style.md`, `01-design-audit.md`, `02-stitch-prompt-<peran>.md` (one file per role; a single `02-stitch-prompt.md` if one role), `DESIGN.md` (one for all roles), optional `html/<halaman>.html`, optional `RESTORE_POINT.md`.
- **User steps afterwards (done in Google Stitch, not by Claude):** upload `DESIGN.md`, paste the Global Prompt, create the Design System Board, approve anchor screens, build screens in batches, audit each batch. Exported screen HTML is what design-plan-builder later reads from the design folder (default `docs/Stitch-design/`).
- **Hands off to:** design-plan-builder (the Stitch export plus `DESIGN.md` become the Design Map sources), or back to the user for Stitch work.
- **Input caveat:** its documented inputs are a UI/UX plan, old prompts or `DESIGN.md`, or reference images. A PRD alone is not a listed input. See `workflow-paths.md`, path D.

## 8. architecture-diagram-builder (1.0.0)

- **Trigger signals:** "architecture diagram", "system map", "data flow", "sequence diagram", "lifecycle of statuses", "explain the architecture to my lecturer, client, or team", mentions Archify.
- **Purpose boundary:** diagrams are for humans only. Coding agents do not use them; the agent reference stays `task.md`. The skill must not add the diagram to `AGENTS.md` or `task.md`, and must not edit any other planning file.
- **Hard needs:** PRD and techstack. `database.md` or a schema is needed for data flow and lifecycle diagrams. Advised: `BACKEND_` and `DESIGN_PLAN_`. Optional: `security.md`. For a running project without documents it may read README, folder structure, or code (sources marked "dari kode").
- **How it works:** 0 input check; 1 choose diagram (default architecture plus lifecycle; also data flow, sequence, workflow), reader (layperson, lecturer or client, developer team), and the key scenario for sequence; 2 write the sourced spec `ARCHITECTURE_<project>.md` (components table with sources, connections table, status transitions) with a readability limit of about 12 to 15 components, approved before drawing; 3 Archify: if an `archify` skill exists under `/mnt/skills/`, use it; if not, write `archify-prompts.md` and explain how to install Archify, never drawing with another tool; 4 checks and hand-over.
- **Produces:** `ARCHITECTURE_<project>.md`, `archify-prompts.md` (when Archify is unavailable), `diagrams/<type>-<project>.html` (when it ran).
- **Maintenance note:** diagrams must be regenerated when stack, database, or business flow changes.

## 9. e2e-test-builder (1.1.0)

- **Trigger signals:** "test the whole website", "E2E", "Playwright", "check data is saved in the database", "port conflict", "run a live server with docker or mock API".
- **Nature:** produces test plans and test files; it does not run tests (no browser, network, or running app in chat). Never claim tests pass without a real execution report. Execution is done by a coding agent or the user locally.
- **Hard needs:** none strict. Reads PRD, design plan page list, schema or ERD, techstack, `AGENTS.md` or `task.md`, or the repo structure. Asks once, grouped: how to run the app and URL or port, database type and access, test-database strategy, user roles and test accounts, seed and reset commands, ports already in use, external services to mock or sandbox.
- **How it works:** recommends the run environment (Docker Compose, mock API, mixed, or dev server plus local DB) and a dedicated E2E port block; builds a test matrix per feature (UI, API, DB, role, priority P0 to P2); writes `TEST-PLAN.md`; generates Playwright files (config, helpers for db, auth, seed, preflight script, specs including an identity smoke spec, access control, visual); writes `RUN-E2E.md`; prepares `TEST-REPORT.md` and a fix loop that classifies failures as app bug, flaky test, or environment.
- **Produces:** `TEST-PLAN.md`, `RUN-ENV.md`, `tests/e2e/**`, `RUN-E2E.md`, `TEST-REPORT.md` template.
- **Principles worth carrying into routing:** tests use a separate test database; verify the server identity before judging the UI; selectors need `data-testid` where roles and labels do not suffice (listed as code-change requests); mock mode cannot test backend and database.
- **Hands off to:** the coding agent or user for execution; failures go back to the coding agent as fix tasks.
- **1.1.0 additions:** `prod-like` run mode, parity specs (same cases against mock and real API), a smoke journey, visual evidence at mobile and desktop widths, and a keyboard pass; templates `prod-smoke.spec.ts` and `visual-evidence.spec.ts`. Still never run by Claude in chat.

---

## 11. dev-handoff-builder (1.0.0)

- **Trigger signals:** "make prompts for the agent", "next task prompt", "continue to the next stage", "checkpoint", "restore point", "the agent says it is done but it is wrong", "which free model for this task", "start development", onboarding a project into a fresh chat before coding.
- **Hard needs:** `AGENTS.md` and `task.md` (from design-plan-builder), plus the documents they cite. If either is missing it stops and routes to design-plan-builder; it does not invent a task list. Soft: `STATE.md` (resume mode).
- **How it works:** 0 detect state or resume, ask once for coding agent, model roster and whether to save prompts in the repo; 1 onboarding: a Project Brief of at most 20 lines plus a pre-flight conflict scan (missing paths, one fact stated two ways, impossible orders, undecided items) reported as decision cards `D-xx`; 2 batch plan (a phase or a slice the user names, tier per task, parallel groups); 3 batch prompt file with one self-contained prompt per task (read-list of at most 6 items, scope fence, rules, steps, verification commands, report format); 4 review loop (pass candidate, fix prompt, decision card, plan change, environment or provider problem; escalate or split after two failures); 5 batch gate and `STATE.md` checkpoint; 6 mid-build changes (no delta documents, owning skill updates the canonical document, reopen affected tasks, token-first for style changes); 7 go-live checklist.
- **Gates:** the user approves the brief and answers blocking decisions, approves the batch plan, verifies each batch before the next prompts are written, and is the only one who sets `Selesai`.
- **Produces:** `PROMPTS_<project>_<batch>.md`, `STATE.md` (about 6 KB, cumulative, with a light variant when a usage limit is near).
- **Hands off to:** security-auditor and e2e-test-builder after a batch or at the end; the owning skill when a document must change; back to itself for the next batch.
- **Boundaries:** it does not write the application code, never claims that a check passed without the user's real output, and never invents commands, paths, scripts or model limits.
