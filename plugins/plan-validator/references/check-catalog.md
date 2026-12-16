# Check catalog

Each check: ID, what to verify, default severity. "Scan" = `scan_artifacts.py` gives a lead; always confirm by reading. Skip checks whose artifacts are absent and mark the layer `NOT VALIDATED` when most checks are skipped.

## Contents
L1 Intake and hygiene · L2 Traceability · L3 Naming and glossary · L4 Database · L5 API contract · L6 Design and tokens · L7 Frontend and Backend plans · L8 Security · L9 Executability (AGENTS.md, task.md) · L10 Test coverage · L11 Version drift · L12 Change-request drift · L13 Go-live readiness

## L1 Intake and hygiene
| ID | Check | Sev |
|---|---|---|
| L1-01 | PRD and techstack exist and are readable | MAJOR if missing |
| L1-02 | Each document has status and (database, contract) version | MINOR |
| L1-03 | No unresolved `[PERLU KONFIRMASI]`/`[NEEDS CONFIRMATION]` in documents marked approved/locked; on Must features | MAJOR |
| L1-04 | No placeholders (`TODO`, `<project>`, `{{}}`, lorem ipsum) | MINOR (MAJOR in locked docs) |
| L1-05 | Project name consistent in file names and titles | MINOR |
| L1-06 | Work mode (UI-first/standard) declared and consistent between contract and task.md | MAJOR |

## L2 Traceability (F → P → E → ENT/table → S → T)
| ID | Check | Sev |
|---|---|---|
| L2-01 | Every F-xx (Must) has at least one page, endpoint (if it stores/reads data), table, and task | BLOCKER |
| L2-02 | Every F-xx (Should/Could) has the same, or is explicitly deferred | MAJOR |
| L2-03 | No P-xx, E-xx, table, S-xx, or T-xx exists without a feature or parent reference | MINOR |
| L2-04 | Dangling IDs: referenced but never defined (scan `dangling_id`) | MAJOR |
| L2-05 | Traceability matrix in DESIGN_PLAN exists and agrees with the documents | MAJOR |
| L2-06 | PRD requirements (functional and non-functional) all map to a feature or are marked out of scope | MAJOR |

## L3 Naming and glossary
| ID | Check | Sev |
|---|---|---|
| L3-01 | One term, one name: entity/field/route/token names agree across PRD, database, contract, UIUX, FRONTEND, BACKEND | MAJOR for fields/endpoints, MINOR for prose |
| L3-02 | Glossary exists in DESIGN_PLAN and is followed | MINOR |
| L3-03 | Naming conventions (case style for routes, tables, fields) uniform | MINOR |

## L4 Database
| ID | Check | Sev |
|---|---|---|
| L4-01 | Every table has purpose, feature link, columns with type/null/default, PK, FKs with delete action | MAJOR |
| L4-02 | Foreign keys indexed; indexes justified | MINOR |
| L4-03 | N:M relations use an explicit pivot table | MAJOR |
| L4-04 | Money is not float/double; time has time zone (scan `db_money_float`, `db_timestamp_tz`) | MAJOR / MINOR |
| L4-05 | Status/type columns have an enum with allowed values and valid transitions | MAJOR |
| L4-06 | User-owned tables have an owner column (for IDOR prevention) or a written reason | MAJOR |
| L4-07 | Sensitive columns listed with treatment (hash, encrypt, never in API/log); passwords only as hash | BLOCKER if plain text |
| L4-08 | Soft delete/audit policy stated and applied consistently | MINOR |
| L4-09 | Migration order follows FK dependencies; seed separates production from sample data; admin seed has no plaintext password | MAJOR |
| L4-10 | Types/features are supported by the DBMS named in techstack | MAJOR |
| L4-11 | Every design form field has a column or is marked derived/not stored | MAJOR |
| L4-12 | Status DRAFT/DISETUJUI/TERKUNCI is justified by the state of the project (backend started while DRAFT is a finding) | MAJOR |

## L5 API contract
| ID | Check | Sev |
|---|---|---|
| L5-01 | Success and error response formats are uniform and every endpoint follows them | MAJOR |
| L5-02 | Every endpoint has feature, page, role, DB table, errors, example JSON; duplicates absent (scan) | MAJOR |
| L5-03 | Every page that shows data or has a form has endpoints | BLOCKER if Must page |
| L5-04 | Every request field maps to a DB column or is marked derived; every response field has a source | MAJOR |
| L5-05 | Sensitive fields never appear in responses (scan `api_sensitive_key`, confirm request vs response) | BLOCKER |
| L5-06 | Role matrix covers every endpoint; protected endpoints cite S-xx | MAJOR |
| L5-07 | Mock section: scenarios per endpoint (success, empty, validation, unauthorized, not-found, server-error, slow), fixtures equal example JSON, switch to real API via one config | MAJOR in UI-first mode, MINOR otherwise |
| L5-08 | Contract is not defined again in DESIGN_PLAN/FRONTEND/BACKEND (they reference E-xx) | MAJOR |
| L5-09 | Contract status does not outrank database.md; field mapping matches the current schema version | MAJOR |
| L5-10 | API style, auth, validation library match techstack | MAJOR |

## L6 Design and tokens
| ID | Check | Sev |
|---|---|---|
| L6-01 | Every UI page P-xx maps to one design source file that exists; no page left `TANPA SUMBER` unresolved | BLOCKER |
| L6-02 | Token names and values identical across DESIGN.md, UIUX, `mockups/styles.css`, FRONTEND (scan `hex_drift`, `css_var_drift`) | MAJOR if names/values conflict, MINOR if only extras |
| L6-03 | `var(--x)` used in mockups is defined (scan) | MAJOR |
| L6-04 | Motion: spec exists; libraries listed in techstack (scan); every effect has `prefers-reduced-motion` fallback; motion tokens identical across files | MAJOR |
| L6-05 | DESIGN.md has the required sections and a `Dial:` line when produced by design-direction-builder; contrast of text/background pairs meets WCAG AA | MAJOR |
| L6-06 | Stitch package: Global Prompt identical across `02-stitch-prompt-*.md`; every hex in prompts is in DESIGN.md and vice versa; no unreplaced placeholders | MAJOR |
| L6-07 | Mockups: self-contained, `data-page`/`data-feature` attributes, working relative links, one file per page, states shown (scan) | MAJOR / MINOR |
| L6-08 | Mockup/preview was approved by the user before per-page HTML was produced (look for the approval note) | INFO |
| L6-09 | Accessibility basics specified (contrast, focus, labels, touch targets) | MINOR |

## L7 Frontend and Backend plans
| ID | Check | Sev |
|---|---|---|
| L7-01 | Route table maps every route to a P-xx and guard; every P-xx has a route and the reverse | MAJOR |
| L7-02 | Component list names props/state and the pages using them; every UI element needed by a page exists in a component or page | MINOR |
| L7-03 | Every E-xx is implemented in BACKEND (handler/service) and consumed in FRONTEND (client/service); none invented | MAJOR |
| L7-04 | Form validation rules in FRONTEND match the contract and database constraints | MAJOR |
| L7-05 | Folder structure, libraries, versions match techstack | MAJOR |
| L7-06 | BACKEND does not redefine the schema; says "see database.md, locked" | MAJOR |
| L7-07 | Env variables listed without secret values | MAJOR if secrets present |

## L8 Security
| ID | Check | Sev |
|---|---|---|
| L8-01 | `security.md` exists with S-xx IDs covering auth, session, RBAC/IDOR, input validation, XSS/CSRF/injection, headers/CORS/cookies, upload, secrets, privacy, logging, dependencies | MAJOR |
| L8-02 | Every protected endpoint has an access rule; every S-xx maps to endpoint/page where relevant | MAJOR |
| L8-03 | IDOR: owner column in schema + ownership rule in contract + test in plan for every user-owned resource | MAJOR |
| L8-04 | No secrets, real keys, or default admin password in any document | BLOCKER |
| L8-05 | Rate limiting and auth-sensitive endpoints (login, reset, upload, payment) have explicit rules | MAJOR |
| L8-06 | Error handling avoids leaking internals | MINOR |

## L9 Executability for the coding agent
| ID | Check | Sev |
|---|---|---|
| L9-01 | `AGENTS.md` exists, lists sources in standard order, every path valid for the root layout (scan `agents_*`, `path_*`) | MAJOR |
| L9-02 | task.md phase order matches the declared mode (scan `task_order`) | MAJOR |
| L9-03 | Every UI task has DESIGN SOURCE, PORT method, motion line, checklist (scan) | BLOCKER (source) / MAJOR |
| L9-04 | Every DB task cites database.md; BE/MOCK tasks cite the contract | MAJOR |
| L9-05 | One task per page P-xx; every endpoint and table covered by a task (scan) | MAJOR |
| L9-06 | Dependencies defined, acyclic, and sensible (UI before DB only with mock/static data) | BLOCKER for cycle |
| L9-07 | Summary table and detail blocks match one-to-one | MAJOR |
| L9-08 | Task granularity: no task spans several pages/modules | MINOR |
| L9-09 | Instructions do not contradict each other (e.g. AGENTS says database locked while a task alters schema) | BLOCKER |
| L9-10 | Change history section exists | MINOR |
| L9-11 | Every task has an execution card: `Baca` (at most 6 items, section or ID level), `Lingkup` (allowed and forbidden paths), `Verifikasi` (real commands and evidence) (scan `task_no_verify`, `task_no_card`) | MINOR |
| L9-12 | `Tingkat` (L, M or H) and `Paralel` are present; tasks in one parallel group do not share files, lockfile or config | MINOR |
| L9-13 | `AGENTS.md` contains anti-slop rules and a report format, and says that design changes are reported, not written as delta documents | MINOR |

## L10 Test coverage (only if e2e artifacts exist)
| ID | Check | Sev |
|---|---|---|
| L10-01 | Every P0 feature has UI/API/DB-level tests in TEST-PLAN | MAJOR |
| L10-02 | Test environment/ports/health endpoint declared; identity check spec present | MINOR |
| L10-03 | Roles and negative cases (unauthorized, IDOR) covered | MAJOR |
| L10-04 | Test IDs map back to F-xx/E-xx | MINOR |

## L11 Version drift
| ID | Check | Sev |
|---|---|---|
| L11-01 | Downstream docs cite the version/status of upstream docs they were built from, and it still matches | MAJOR |
| L11-02 | Change history dates are consistent with statuses (locked before approved is a finding) | MINOR |
| L11-03 | Old copies of the same artifact (v1/v2 DESIGN.md, duplicate AGENTS.md) are identified and one is declared authoritative | MAJOR |

## L12 Change-request drift
| ID | Check | Sev |
|---|---|---|
| L12-01 | No delta, addendum or "changes" document sits beside a canonical document without being folded in (scan `delta_document`) | MAJOR |
| L12-02 | Each value changed by a delta (names, counts, enums, limits, periods) is identical in the canonical document and every document that cites it; no value appears two ways inside one document | BLOCKER when the schema or contract is locked, else MAJOR |
| L12-03 | Finished tasks touched by a change are reopened in `task.md` with a reason | MAJOR |
| L12-04 | A global style change is planned token-first (tokens, one pilot page, then a sweep) and `DESIGN.md`, `UIUX` and the design source agree on tokens | MAJOR |
| L12-05 | Version and change history of each changed canonical document were updated | MINOR |

## L13 Go-live readiness
| ID | Check | Sev |
|---|---|---|
| L13-01 | A `[DEP]` task or go-live phase exists (scan `task_no_deploy`) | MAJOR |
| L13-02 | Hosting section of `techstack.md` names environments, and an env variable list or `.env.example` exists with types and scopes | MAJOR |
| L13-03 | The plan has a contract parity step: the same cases against mock and real API (section 7.4 of the contract, `[INT]` tasks) when the project is UI-first | MAJOR |
| L13-04 | Security parameters in the plan (hashing cost, token lifetime, rate limits) are stated once, and tests are required to use the production values | MAJOR |
| L13-05 | Origin, CSRF and CORS rules in `security.md` cover plain GET without an Origin header, server-side calls and health checks | MINOR |
| L13-06 | Auth screens define an error state, not only a loading state | MINOR |
| L13-07 | No placeholder root page or mock flag is left on in production configuration (when configuration files are provided) | MAJOR |
| L13-08 | A rollback or previous-version note exists | MINOR |
