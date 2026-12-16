# Claude Skills

A collection of custom skills (Agent Skills) for Claude. This repository is the **primary source**: every change is made here, and the zips are then uploaded to each Claude account.

The full rules for changing this repository are in [AGENTS.md](AGENTS.md), which is written in Indonesian.

## Skill list

| Skill                                                                | Version | Status | Summary                                                                                                                                                                                                                   |
| -------------------------------------------------------------------- | ------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [prd-builder](skills/prd-builder/)                                   | 1.0.0   | active | Builds a PRD from scratch through an interview; outputs `PRD_<project>.md` plus supporting files                                                                                                                          |
| [techstack-recommender](skills/techstack-recommender/)               | 1.0.0   | active | Reads the PRD and recommends a tech stack; outputs `techstack.md`                                                                                                                                                         |
| [database-builder](skills/database-builder/)                         | 1.0.0   | active | Designs the database from the PRD and techstack (entities, relations, ERD, tables, data security, seed data); outputs `database.md`                                                                                       |
| [design-direction-builder](skills/design-direction-builder/)         | 1.0.0   | active | Proposes three design directions from the PRD and techstack, builds HTML mockups, and locks the chosen one into an official Stitch `DESIGN.md`                                                                            |
| [design-plan-builder](skills/design-plan-builder/)                   | 1.5.0   | active | Work plan for a website (UI/UX, Frontend, Backend) plus static HTML mockups                                                                                                                                               |
| [stitch-design-builder](skills/stitch-design-builder/)               | 2.0.0   | active | Turns a design plan or reference images into a ready-to-use package for Google Stitch                                                                                                                                     |
| [architecture-diagram-builder](skills/architecture-diagram-builder/) | 1.0.0   | active | Prepares data and prompts for Archify so a website or app architecture is readable by humans; outputs `ARCHITECTURE_<project>.md` plus HTML diagrams                                                                      |
| [dev-handoff-builder](skills/dev-handoff-builder/)                   | 1.0.0   | active | Build phase as a loop between a chat model and a coding agent on free-tier models: project onboarding, batch plan, one self-contained prompt per task, fix prompts, checkpoints (`STATE.md`), go-live checklist; outputs `PROMPTS_<project>_<batch>.md` and `STATE.md` |
| [e2e-test-builder](skills/e2e-test-builder/)                         | 1.1.0   | active | Builds a local E2E test plan and test files (UI, features, API, backend, database), with Docker or mock API and port recommendations; outputs `TEST-PLAN.md`, `RUN-ENV.md`, and Playwright tests                          |
| [api-contract-builder](skills/api-contract-builder/)                 | 1.1.0   | active | Builds an API contract from the PRD, techstack, `database.md`, and page map, plus a UI-first mock strategy; outputs `API_CONTRACT_<project>.md`                                                                           |
| [website-workflow-coordinator](skills/website-workflow-coordinator/) | 1.1.0   | active | Coordinates the website skill chain: detects the project stage from existing files, routes to the next skill and the files to attach, and maps the impact of changes, without reading each skill one by one               |
| [security-auditor](skills/security-auditor/)                         | 1.1.0   | active | Audits the code a coding agent built against `security.md`, `API_CONTRACT_<project>.md`, `database.md`, and `techstack.md`; outputs `SECURITY_REPORT_<project>.md`, parallel-safe `SEC-xx` fix tasks, and a restore point |
> The **Version** column must always equal the top entry of that skill's `CHANGELOG.md`.

## How this repository works

### Purpose

This repository is the single source of truth for a chain of custom Claude skills. Together they take a website or web app from a rough idea, through planning documents, to a work plan that a coding agent can follow, and finally to end-to-end tests.

Each skill owns one set of documents. Skills hand work to each other through files, not through chat memory. Every stage can therefore run in a separate conversation, or on a different Claude account, as long as the right files are attached.

### Repository layout

```
.
├── README.md             # this file: skill list, versions, and how everything works
├── AGENTS.md             # rules for the coding agent that maintains this repository
├── scripts/build.py      # validates a skill and packages it as dist/<name>.zip
├── skills/<name>/
│   ├── SKILL.md          # required; frontmatter "name" must equal the folder name
│   ├── CHANGELOG.md      # required; its top entry is the skill's current version
│   ├── references/       # optional; read only when the skill needs them
│   └── scripts/          # optional; helper scripts used by the skill
└── dist/                 # build output (zips), never committed
```

One skill is one self-contained folder. Skills never share files with each other; a shared file is copied into each skill that needs it.

### The website design workflow

```mermaid
flowchart TD
    PRD["1. prd-builder<br/>PRD_project.md"] --> TS["2. techstack-recommender<br/>techstack.md"]
    TS --> DD["3. design-direction-builder (optional)<br/>DESIGN.md"]
    TS --> SRC{"Is the PRD enough to<br/>represent the screens in Stitch?"}
    DD --> SRC
    SRC -- "Yes: Stitch first" --> ST["7. stitch-design-builder<br/>then design the screens in Google Stitch"]
    SRC -- "No: plan first" --> DP1["6. design-plan-builder, first run<br/>feature list, page map, UI/UX"]
    DP1 -- "Using Stitch" --> ST
    DP1 -- "Not using Stitch" --> DB
    ST --> DB["4. database-builder<br/>database.md"]
    DB --> API["5. api-contract-builder<br/>API_CONTRACT_project.md"]
    API --> DP["6. design-plan-builder, final or update run<br/>task.md, AGENTS.md, security.md"]
    DP --> HAND["11. dev-handoff-builder<br/>prompts per task, STATE.md"]
    HAND --> BUILD["Build: coding agent<br/>reads AGENTS.md, then task.md"]
    BUILD --> E2E["9. e2e-test-builder<br/>test plan and Playwright tests"]
    DP -. optional .-> ARCH["8. architecture-diagram-builder<br/>diagrams for humans"]
```

Stages 3, 7, and 8 are optional, and so are the database and API contract stages on very small projects. In the plan-first route, `design-plan-builder` runs twice: once to produce the feature list, page map, and UI/UX, and once more in update mode to attach the Stitch screens, `database.md`, and the API contract.

### Stages, inputs, and outputs

| #   | Skill                                                         | Needs                                                                                                   | Produces                                                                                                          |
| --- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| 1   | `prd-builder`                                                 | the idea                                                                                                | `PRD_<project>.md`                                                                                                |
| 2   | `techstack-recommender`                                       | PRD                                                                                                     | `techstack.md`                                                                                                    |
| 3   | `design-direction-builder` (optional)                         | PRD, techstack                                                                                          | `design-direction.md`, `mockup-arah-a/b/c.html`, `DESIGN.md`                                                      |
| 4   | `database-builder`                                            | PRD, techstack                                                                                          | `database.md`                                                                                                     |
| 5   | `api-contract-builder`                                        | PRD, techstack, and strongly advised `database.md`                                                      | `API_CONTRACT_<project>.md`                                                                                       |
| 6   | `design-plan-builder`                                         | PRD, techstack; optionally `DESIGN.md`, the design folder, `database.md`, the API contract              | `DESIGN_PLAN_`, `UIUX_`, `FRONTEND_`, `BACKEND_<project>.md`, `security.md`, `task.md`, `AGENTS.md`, `mockups/`   |
| 7   | `stitch-design-builder` (optional)                            | a UI/UX plan, old Stitch prompts or `DESIGN.md`, or reference images                                    | `00-konsistensi-aset-style.md`, `01-design-audit.md`, `02-stitch-prompt-<role>.md`, `DESIGN.md`, optional `html/` |
| 11  | dev-handoff-builder                                           | AGENTS.md, task.md and the documents they cite                                                          | PROMPTS_<project>_<batch>.md, STATE.md; prompts per task for the coding agent, batch by batch                     |
| 8   | `architecture-diagram-builder` (optional)                     | PRD, techstack, and `database.md` for data-flow diagrams                                                | `ARCHITECTURE_<project>.md`, Archify prompts or HTML diagrams                                                     |
| 9   | `e2e-test-builder`                                            | any of the PRD, design plan, schema, techstack, or the repository                                       | `TEST-PLAN.md`, `RUN-ENV.md`, `tests/e2e/`, `RUN-E2E.md`, `TEST-REPORT.md` template                               |
| 10  | `security-auditor` (runs after the build, before or with E2E) | the built code, plus `security.md`, API contract, `database.md`, `techstack.md`, `AGENTS.md`, `task.md` | `SECURITY_REPORT_<project>.md`, `SEC-xx` fix tasks, `RESTORE_POINT.md`                                            |
Architecture diagrams are for people only. The coding agent follows `AGENTS.md` and `task.md`, never the diagrams. `e2e-test-builder` writes tests but does not run them; tests count as passing only after a real run reports it.

### Choosing the design source: Stitch first or plan first

Check whether the PRD is enough to design the screens in Google Stitch:

1. It lists the pages or screens, or every feature maps clearly to a screen, per user role.
2. Each core screen has a purpose, the content or data it shows, and its main actions.
3. Roles and the screens each role can see are defined.
4. Key flows between screens, and important states such as empty or error, are described.
5. The platform (desktop, mobile, or both) and the interface language are stated.
6. Visual intent is clear: mood, brand, colors, a reference, or an existing `DESIGN.md`.

- Items 1, 2, 3, and 5 are met: design in Stitch right after the PRD is locked.
- Only item 6 is missing: run `design-direction-builder` first to get a `DESIGN.md`, then design in Stitch.
- Item 1 or 2 is missing: run `design-plan-builder` first, then Stitch.

Never use Stitch screens and plan mockups as the source of truth for the same page.

### Working modes: standard or UI-first

`api-contract-builder` asks which mode the project uses, and `design-plan-builder` follows the answer when it writes `task.md`.

| Mode | Task phase order |
| ---- | ---------------- |
| Standard (backend first) | Foundation, Database, Backend, UI per page, Integration, Testing and security |
| UI-first with a mock API | Foundation, Mock, UI per page, Database, Backend, Integration (replace the mock), Testing and security |

UI-first changes the default order, so the user must approve the new order before `task.md` is written. It also requires `database.md` to be locked before the API contract is approved.

### Build phase: chat model plus coding agent

`dev-handoff-builder` runs the build phase as a loop. A chat model reads the project, finds conflicts in the plan, splits `task.md` into batches, and writes one self-contained prompt per task. A coding agent runs each prompt in a fresh session. The user verifies, reports back, and moves a task from `Review` to `Selesai`. After each batch a `STATE.md` checkpoint is written so work can continue in another chat or account. It is designed for free-tier models: short prompts, a model tier per task, and a manual fallback when a provider is down.

### Approval gates and document statuses

- Every skill pauses for the user's approval at defined points, for example after the PRD summary, the entity list, the endpoint list, the feature list and page map, or the mockup preview. Skills do not skip these gates.
- `database.md` and `API_CONTRACT_<project>.md` move through `DRAFT`, `DISETUJUI` (approved by the user), and `TERKUNCI` (locked, so the backend may be built on it). A status changes only on explicit user approval.
- Tasks in `task.md` move through `Belum`, `Sedang dikerjakan`, `Review`, `Selesai`, and `Terblokir`. Only the user moves a task from `Review` to `Selesai`.
- Anything a skill could not decide is marked `[PERLU KONFIRMASI]` and reported at the end of its run.

### Traceability IDs

Documents refer to each other by ID instead of copying content: `F-xx` features, `P-xx` pages, `E-xx` endpoints, `ENT-xx` entities, `S-xx` security rules, and `T-xx` tasks. Each fact is defined once in its owning document; other documents point to it.

### Changing something later

A change belongs to the skill that owns the document. Run that skill in update mode first, then the downstream skills in order.

| What changed | Re-run, in order |
| ------------ | ---------------- |
| PRD (feature added or removed) | `prd-builder`, then `techstack-recommender` if the stack is affected, then `database-builder`, `api-contract-builder`, `design-plan-builder`, then diagrams and E2E tests |
| Tech stack | `techstack-recommender`, then `database-builder`, `api-contract-builder`, `design-plan-builder`, diagrams, E2E run environment |
| Database schema | `database-builder`, then `api-contract-builder`, `design-plan-builder`, diagrams, E2E tests |
| API contract | `api-contract-builder`, then `design-plan-builder`, E2E tests |
| Design tokens or visual direction | `design-direction-builder` or `stitch-design-builder`, then `design-plan-builder` |
| A rule, schema or visual style changes after building started | the owning skill in update mode, then plan-validator (change-request mode) if installed, then dev-handoff-builder to reopen affected tasks |

### Using the coordinator skill

`website-workflow-coordinator` is a map of the whole chain, so an AI does not have to read every skill first. Ask it things like "my project only has a PRD, what is next?", "which files do I attach to the next skill?", or "I changed the schema, what must I update?".

It reads the files you attach, works out which stage the project is in, names the next skill, the files to attach, and the decisions to carry over, and explains which approval gates to expect. It also detects when a later document is out of date after a change. It does not do any stage's work itself. If the next skill is not installed in the current Claude account, it says so instead of imitating it.

For long projects it can keep an optional `WORKFLOW_<project>.md` progress file that doubles as a restore point for continuing in another Claude account.

### Maintaining the skills

Skills are designed and updated in a Claude chat. The files are then placed in this repository, and the zips are uploaded to each Claude account.

1. Design or update the skill in a Claude chat. Claude produces the changed files.
2. Place the files in `skills/<name>/`, add a new entry at the top of that skill's `CHANGELOG.md`, and update the Version column in the table above.
3. Run `python scripts/build.py <name>`. It must report `[OK]`.
4. Make one commit per skill, using the format `<type>(<skill>): <short summary in lowercase>`, where type is `feat`, `fix`, `docs`, `refactor`, or `chore`.
5. Create an annotated tag `<name>-vX.Y.Z`, then push `main` and the tags.
6. Run `python scripts/build.py --all` and upload the zips from `dist/` to each Claude account.

Versions follow SemVer per skill. MAJOR means the workflow or output format changed so results are no longer comparable. MINOR means a new step, feature, question, or reference file. PATCH means wording fixes and small adjustments. The top entry of a skill's `CHANGELOG.md` is the source of truth for its version.

When a skill's inputs, outputs, approval gates, statuses, or file names change, update the registry and flow cards of `website-workflow-coordinator` in the same round of work. Otherwise its map goes stale. The full rules for the agent that maintains this repository are in [AGENTS.md](AGENTS.md), which is written in Indonesian.
