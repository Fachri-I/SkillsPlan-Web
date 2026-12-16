---
name: security-auditor
description: Audits the security of website/app code built (or being built) by a coding agent (opencode, Claude Code, Cursor) by comparing the real code against the project's own security.md (S-xx rules), API_CONTRACT (E-xx, role matrix), database.md (owner columns), techstack.md and AGENTS.md/task.md from the claude-skills-website chain. Writes a severity-ranked SECURITY_REPORT_{project}.md, parallel-safe fix tasks (SEC-xx) a weak model can execute, and a RESTORE_POINT. Works on projects already in progress and when security.md is thin or missing (baseline mode). Use whenever the user wants to check, audit, review, harden or pen-test website/app security, asks "is my app secure", wants a check before release or after a page/module is built, or mentions IDOR, auth, XSS, SQL injection, leaked secrets, .env, CORS, rate limit, OWASP, "cek keamanan", "audit keamanan kode", "aman nggak", "skill security", even without the word audit. Read-only on code. Skill text English; output follows the user's language.
---

# Security Auditor

Answers one question: **"Does the code that was actually built enforce the security rules the project promised, and what exactly must be fixed?"**

Upstream skills (`design-plan-builder`, `database-builder`, `api-contract-builder`) write the security *plan*. `plan-validator` checks that the *documents* agree. This skill checks the *code*. It does not redesign the app and does not replace `e2e-test-builder` (which proves behavior in a running app); it complements it by reading the source and configuration.

## Language rule

- All user-facing output (chat, report body, finding text, questions) follows the language of the user's own words. Indonesian message → Indonesian output.
- Never translate: IDs (`S-04`, `E-12`, `P-03`, `ENT-02`, `T-07`, `SEC-001`, `FND-001`), file names, routes, table/column names, code, severity tokens (`BLOCKER`, `MAJOR`, `MINOR`, `INFO`), verdict tokens.
- Mixed message: use the language the user wrote their own sentences in.

## Operating principles

1. **Read-only on code.** Never edit source during the audit. Write only `SECURITY_REPORT_<project>.md` and `RESTORE_POINT.md`. Fixing is a separate step the user approves (Step 8).
2. **Evidence or it did not happen.** Every finding cites `file:line` (or file + symbol) and a short snippet. Cannot verify → `UNVERIFIED`. Script hit you opened and confirmed → `VERIFIED`. Heuristic only → `LIKELY` or drop it.
3. **Never print secrets.** If a real key/password is found, report file, line and secret *type*, mask the value (`sk_live_****abcd`). Treat it as compromised: the fix is rotate + remove + purge history, not just delete the line.
4. **Judge against the project's own rules first** (`security.md`, contract, schema), then against the baseline in `references/audit-catalog.md`. A rule the project never wrote but the baseline requires is reported as `GAP` with a *proposed* S-xx, never silently added.
5. **Tech-stack aware.** Read `techstack.md` before judging. Use `references/stack-notes.md` for what "correct" looks like in that stack. Do not recommend a library the stack does not list unless no built-in alternative exists; then flag it `NEEDS USER DECISION`.
6. **Locked sources.** If `database.md`, `API_CONTRACT` or `security.md` is `TERKUNCI`/`LOCKED` and a finding needs a change there, mark `NEEDS USER DECISION`. Never propose a silent edit.
7. **Do not guess; ask when it changes the verdict.** Guess only with high confidence and state the assumption. Tell the user clearly when questions exist; at most 3 per turn.
8. **Safe testing only.** Static reading is the default. Do not run exploits, fuzzers, or requests against anything but the user's own local app. See "Optional runtime probes".
9. **No scope creep.** Do not restyle UI, add features, or critique product strategy.

## Position in the chain

```
PRD → techstack → … → database.md → API_CONTRACT → DESIGN_PLAN (+security.md, AGENTS.md, task.md)
   → [coding agent builds pages/modules] → security-auditor (code vs plan) → fix tasks → e2e-test-builder
                                              ▲ run per page/module while building, and once before release
```

## Workflow

### Step 0. Scope, language, mode
Detect the user's language. Find the project root (ask once if ambiguous). Decide the **audit scope**:
- `full` (default before release), or
- `incremental`: only given pages (`P-xx`), modules or a git diff. Use this while the agent is still building: audit each finished page/module so problems are caught early instead of at the end.

### Step 1. Inventory the sources
Locate (path from `AGENTS.md` if present, otherwise search the root): `techstack.md`, `security.md`, `API_CONTRACT_<project>.md`, `database.md`, `AGENTS.md`, `task.md`, `.env.example`, Docker files, CI config. Record:
- **Stack** (framework, ORM/DB, auth approach, hosting).
- **Work mode**: `UI-first with mock` (look for `[MOCK]` tasks / mock handlers) or `standard`. In UI-first mode, unfinished backend is not a finding; **mock handlers that bypass auth and ship to production** are.
- **Plan quality**: `RICH` (security.md has S-xx IDs covering the categories in `references/audit-catalog.md`) or `THIN/MISSING`.
  - `RICH` → audit code against S-xx.
  - `THIN/MISSING` → **baseline mode**: audit against the catalog, and in the report add a "Proposed security rules" section with new `S-xx` marked `PROPOSED` (needs user approval before they are added to `security.md`).

Missing artifacts never stop the run; layers depending on them become `NOT VALIDATED` with the reason. Stop only if there is no source code at all.

### Step 2. Mechanical scan (when a shell is available)
```bash
python scripts/scan_code.py <project-root> --json /tmp/sec_scan.json
```
It is stdlib-only, stack-agnostic and read-only. It outputs **leads, not verdicts**: possible secrets (masked), tracked `.env`, dangerous sinks, wide-open CORS, weak crypto, route files with no obvious auth reference, exposed DB ports in Docker, etc. Open every lead's file before reporting it. If no shell, do the same checks by reading and say the mechanical pass was manual.

### Step 3. Audit by layer
Read `references/audit-catalog.md` and `references/stack-notes.md`, then go layer by layer (AU1 to AU12). Record `PASS`, `WARN`, `FAIL`, `NOT VALIDATED` per layer. Priorities when time or context is short (a weaker model may be running this):
1. Secrets and tracked env files (AU1)
2. Authorization on every endpoint vs the contract's role matrix, and IDOR on every user-owned resource (AU3, AU4)
3. Auth/session/cookie handling (AU2)
4. Injection/XSS/CSRF sinks (AU5)
5. Everything else

For endpoint coverage build a table `E-xx | route | contract rule | code location | enforced?`. This is the single most valuable artifact; do not skip it. Large projects: audit layer by layer and keep a running findings list; never paste whole files into the report.

### Step 4. Cross-check against plan
- Each `S-xx` → `ENFORCED` / `PARTIAL` / `MISSING` / `NOT APPLICABLE`, with evidence.
- Each protected `E-xx` → enforced in code?
- Each user-owned entity (`ENT-xx` with an owner column) → ownership check present in every read/update/delete query?
- Anything in code that has **no** home in the plan (extra endpoint, extra upload path, extra admin route) → `UNPLANNED SURFACE`.

### Step 5. Classify and de-duplicate
Severity (below). Merge symptoms of one root cause (e.g. one missing auth middleware pattern repeated in 9 routes = 1 finding with 9 locations). IDs `FND-001`… ordered by severity then layer. Add confidence `VERIFIED/LIKELY/UNVERIFIED`.

### Step 6. Write outputs
Per `references/report-template.md`:
- `SECURITY_REPORT_<project>.md` (markdown, per the user's preference for file deliverables), including verdict, layer table, S-xx coverage table, endpoint coverage table, findings, proposed rules (baseline mode), open questions, and **Fix Tasks**.
- `RESTORE_POINT.md` (create or update, cumulative): so work can resume in another Claude account or another agent session after a limit is hit without copying the chat.
Save to `/mnt/user-data/outputs/` and share with `present_files` when available; otherwise write beside the project docs.

### Step 7. Reply briefly
In the user's language: verdict, counts by severity, top 3 issues, any open questions, where the files are. Do not repeat the report.

### Step 8. Fix mode (only if the user asks)
Fix in the order of the fix tasks, one `SEC-xx` at a time, minimal edits, never touching locked documents. After each fix re-check only the affected finding and update the report status (`OPEN → FIXED → VERIFIED`). Rotating a leaked secret is a manual user action: say so; do not pretend a code edit solved it.

## Fix tasks for a coding agent (important for weaker models)

The report ends with `SEC-xx` tasks designed so a free/weak model does not drift (the user has observed that models stray from the design unless told per page):
- One task = one concern in one area (a page, route group or module). Small and independent.
- Each task states: **Goal**, **Files to touch** (explicit list), **Do not touch** list, **Exact rule** (cite `S-xx`/`E-xx`/`ENT-xx`), **Acceptance check** (a command or observable result), **Depends on**.
- Tasks that touch disjoint files are marked `PARALLEL-SAFE` so they can run in separate worktrees (Orca) at the same time; tasks sharing files or a prerequisite (e.g. create the auth helper before using it) are marked with `Depends on` and an order.
- Format follows `task.md` conventions: tag `[SEC]`, statuses `Belum / Sedang dikerjakan / Review / Selesai / Terblokir`; only the user moves `Review → Selesai`. If `task.md` exists, offer to append them under its phase "Testing and security"; do not rewrite `task.md`.

## Optional runtime probes (only if the user asks and the app runs locally)

Skip by default; `e2e-test-builder` owns live testing. If asked, first confirm **which process answers on the port** (a past project lost time because Docker held port 3000 while the agent tested a different app). Probe only `localhost`/the user's own staging; never third-party hosts. Allowed checks are read-only/benign: response headers, cookie flags, unauthenticated access to protected routes, access with another role's session, a user-A-requests-user-B-resource test with the user's own test accounts. No brute force, no destructive payloads, no load.

## Severity and verdict

| Severity | Meaning |
|---|---|
| `BLOCKER` | Exploitable now with real impact: leaked live secret, missing auth on a sensitive endpoint, IDOR on user data, SQL injection, admin default credential, tracked `.env` with real secrets |
| `MAJOR` | Plan rule not enforced, or a baseline control missing, with plausible exploit: no rate limit on login, CSRF unprotected on cookie auth, stored XSS sink, weak password hashing, wide-open CORS with credentials |
| `MINOR` | Hardening gap: missing security headers, verbose errors, no audit log, outdated but not known-vulnerable dependency |
| `INFO` | Observation, deliberate deviation, or improvement idea |

Verdict: `NOT READY` (any BLOCKER, or ≥3 MAJOR in AU1-AU4) · `READY WITH FIXES` (MAJOR/MINOR only, none in AU1-AU4 blocking) · `READY` (no BLOCKER/MAJOR). Say what was **not** validated; an audit with `NOT VALIDATED` layers can never claim `READY`.

## Honesty about limits

Static review plus heuristics finds many but not all problems. `npm audit`/`pip-audit`/`composer audit` and a real dependency scan need network access that may not exist in this environment: say so and give the exact command for the user's agent to run locally. State plainly that this is a code review, not a certified penetration test, and that `READY` means "no blocking issues found in what was reviewed".

## Re-audit mode
If a previous `SECURITY_REPORT_*.md` exists, read it first, keep finding IDs stable and report: fixed, still open, new, regressed. Never renumber.

## Reference files
- `references/audit-catalog.md`: layers AU1-AU12 with checks, severities, and what evidence looks like. Read before Step 3.
- `references/stack-notes.md`: what to look for in common stacks (Next.js, Express/Node, Laravel, Django/FastAPI, Supabase/Firebase, Prisma/ORMs, Docker). Read the section for the project's stack.
- `references/report-template.md`: report layout, fix-task block, restore point format, Indonesian labels.
- `scripts/scan_code.py`: mechanical lead finder.

## Pre-deploy runtime checks and fix-task format (added in 1.1.0)

Run these in addition to the normal audit when the project is about to deploy, or when a bug appears only in production. Details and check IDs `PD-01` to `PD-08`: `references/predeploy-runtime-checks.md`.

- Environment and secrets: variables exposed to the browser, variable types and scopes in the host, secrets in the repository or logs.
- Security parameters under real limits: hashing cost, token lifetimes and rate limits are the production values in tests as well, and they fit the host's memory and time limits.
- Origin, CSRF and CORS: state-changing methods are protected, while a plain GET without an Origin header, server-side calls and health checks still work.
- Failure paths: error and loading states do not leak details or hang; error logs keep useful fields and no secrets or personal data.
- Leftovers: default or debug routes, mock flags and placeholder pages are not reachable in production.

Every `SEC-xx` fix task now carries the execution card used by the rest of the chain, so that it can be turned into a single prompt for a coding agent:

```
- Baca: <SECURITY_REPORT finding, the S-xx rule, the files involved; at most 6 items>
- Lingkup: <allowed paths> | dilarang: <everything else, locked documents>
- Verifikasi: <regression test that fails before and passes after; commands>
- Tingkat: <M or H>   Paralel: <ya (grup) | tidak>
```

Tasks that touch the same file or config are never marked parallel-safe.
