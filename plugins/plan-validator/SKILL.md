---
name: plan-validator
description: Validates the whole website/app planning package from the claude-skills-website skill chain (PRD, techstack, DESIGN.md, Stitch files, database.md, API_CONTRACT, DESIGN_PLAN/UIUX/FRONTEND/BACKEND, security.md, AGENTS.md, task.md, mockups, E2E plans) and writes a severity-ranked VALIDATION_REPORT_{project}.md with verdict, traceability gaps, cross-document contradictions, and a fix plan naming which skill to rerun. Use whenever the user wants to validate, audit, review, or cross-check project plan or design documents, asks if documents are consistent, complete, contradictory, or ready for a coding agent (opencode, Claude Code), or wants a final check before coding, even without saying "validator". Also trigger on Indonesian phrases like "validasi perancangan", "cek konsistensi dokumen", "audit PRD sampai task.md", "apakah rancangan siap dibangun". Also covers mid-build change requests and pre-deploy checks. Read-only by default. Skill text is English; user-facing output follows the user's language.
---

# Plan Validator

Audits the complete planning package of a website/app project and answers one question: **"Can a coding agent build this without guessing, and will what it builds be correct, consistent, and safe?"**

It validates; it does not redesign. It reads every artifact, cross-checks them against each other and against the chain's own rules, and reports findings with evidence. Fixing is a separate, optional, approved step.

## Language rule (important)

- **All user-facing output follows the language of the user's own words**: chat replies, the report body, headings, finding text, questions. Indonesian message → Indonesian output; English → English; another language → that language.
- Mixed message: use the language the user wrote their own sentences in, not the language of pasted text.
- If the user names a language explicitly, that wins.
- Never translate: IDs (`F-01`, `P-03`, `E-12`, `S-04`, `T-07`, `ENT-02`), file names, routes, table/column/token names, code, severity tokens (`BLOCKER`, `MAJOR`, `MINOR`, `INFO`), and verdict tokens. Quoted evidence stays in the source document's language.
- Source documents are often Indonesian while the user writes English (or the reverse). Recognize both marker spellings (see `references/chain-conventions.md`).
- Label translations for the report: `references/report-template.md`.

## Operating principles

1. **Read-only.** Never edit a source document during validation. Write only the report (and restore point if applicable).
2. **Evidence or it did not happen.** Every finding cites file + section/ID/line and a short quote or value. If you could not verify, say `UNVERIFIED`; do not assert.
3. **Confirm script signals.** `scripts/scan_artifacts.py` produces leads. Open the cited file and confirm before reporting as `VERIFIED`. Heuristic leads you could not confirm are reported as `LIKELY` or dropped.
4. **Validate against the project's own rules**, not personal taste. The rules are the chain's conventions (`references/chain-conventions.md`) plus what each document itself declares (stack, mode, locked status).
5. **Upstream first.** A defect in PRD/techstack/database causes downstream "defects". Report the root cause once and list downstream symptoms under it rather than as separate findings.
6. **Locked sources.** If a document is `TERKUNCI`/`LOCKED` and a finding requires changing it, flag it as `NEEDS USER DECISION`; never propose a silent edit.
7. **Do not guess; ask when it matters.** If a decision changes the verdict (e.g. which mode the project uses, where the design folder is), ask. Guess only when confidence is high, and state the assumption. Tell the user clearly when questions exist, at most 3 per turn.
8. **No scope creep.** Do not add features, restyle designs, or critique product strategy. Judge consistency, completeness, executability, security hygiene.

## Position in the chain

```
PRD → techstack → design-direction/DESIGN.md → (Stitch package) → database.md
    → API_CONTRACT → DESIGN_PLAN (+UIUX/FRONTEND/BACKEND/security/AGENTS/task) → E2E plan
                         ▲ plan-validator checks all of the above, end to end
```

## Workflow

### Step 0. Scope and language
Detect the user's language. Find the project root (ask once if ambiguous: "Where is the project folder?"). If the user pasted or attached files instead of a folder, work from `/mnt/user-data/uploads`.

### Step 1. Inventory
List the artifacts present and absent, using the table in `references/chain-conventions.md`. Determine:
- **Work mode:** `UI-first with mock` (look for `[MOCK]` tasks, API contract section on mock) or `standard` (database → backend → UI).
- **Design source:** Stitch folder (default `docs/Stitch-design/`) or mockups only.
- **Locked state:** status of `database.md`, `API_CONTRACT`, `DESIGN_PLAN`.

Missing artifacts do not stop the run. Layers that depend on them become `NOT VALIDATED` with the reason. Stop only if nothing relevant exists; then say which skill creates the first artifact (`prd-builder`).

### Step 2. Scan (when a shell is available)
```bash
python scripts/scan_artifacts.py <project-root> --json /tmp/scan.json
```
Read the printed signals. If no shell is available, perform the same checks by reading the files; say in the report that the mechanical pass was done manually.

### Step 3. Validate by layer
Work through the layers in `references/check-catalog.md` (L1 to L13). Read the catalog before starting. For each layer record `PASS`, `WARN`, `FAIL`, or `NOT VALIDATED`. Read documents fully where the check needs judgment (contradictions, naming drift, security gaps); use the scan only to point you to places.

Large projects: validate layer by layer and keep a running findings list so context does not bloat. Do not paste whole documents into the report.

### Step 4. Classify and de-duplicate
Assign severity (below). Merge symptoms of one root cause. Give stable IDs `V-001`, `V-002`, ... in the order of severity then layer. Add confidence `VERIFIED` / `LIKELY` / `UNVERIFIED`.

### Step 5. Write the report
Create `VALIDATION_REPORT_<project>.md` (markdown, per the user's preference for file deliverables) following `references/report-template.md`. Save to `/mnt/user-data/outputs/` and share with `present_files` when available, otherwise write beside the project docs.

### Step 6. Reply briefly
In the user's language: verdict, counts by severity, the top 3 issues, any open questions, and where the report is. Do not repeat the report.

### Step 7. Fix mode (only if the user asks)
Order: upstream first (PRD → techstack → design direction → database → API contract → design plan → task/AGENTS). Make minimal edits, add a change-history entry, bump the version per the document's own rule (PATCH text, MINOR compatible additions, MAJOR breaking). Skip anything locked without explicit approval. When a fix is large, prefer routing to the owning skill in update mode (table in the report template). Afterwards re-run the affected layers and update the report.

### Re-validation mode
If a previous `VALIDATION_REPORT_*.md` exists, read it first and keep finding IDs stable. Report: resolved, still open, new, regressed. Never renumber old findings.

## Severity and verdict

| Severity | Meaning | Examples |
|---|---|---|
| `BLOCKER` | A coding agent would build the wrong thing, or the build is unsafe or impossible | Contradiction between two locked sources; UI task with no design source; dependency cycle in `task.md`; sensitive field returned by an endpoint; Must feature with no page/endpoint/table |
| `MAJOR` | Likely rework or wrong behavior, but a human could notice | Dangling ID; missing path; API contract outranks its schema status; motion library not in techstack; unresolved `[PERLU KONFIRMASI]` on a Must feature |
| `MINOR` | Inconsistency with low build impact | Naming drift in prose, token hex drift in comments, missing version line |
| `INFO` | Observation or improvement | Optional artifact absent, style suggestion |

**Verdict:** `FAIL` if any BLOCKER. `PASS WITH WARNINGS` if no BLOCKER but at least one MAJOR. `PASS` if only MINOR/INFO. Add **Ready for coding:** `YES`, `NO`, or `CONDITIONAL` (list the conditions). A layer marked `NOT VALIDATED` caps the verdict at `PASS WITH WARNINGS`.

## Finding format

```
### V-007 [MAJOR][VERIFIED] <short title in user's language>
- Where: API_CONTRACT_x.md §4 E-12; task.md T-15
- Evidence: "<short quote or value>" vs "<short quote or value>"
- Impact: <what the coding agent or user would get wrong>
- Fix: <smallest change that resolves it>
- Owner: api-contract-builder (update mode)   Needs user decision: no
```

### Change-request mode
Use when the plan changed after building started: the user says a rule, schema or visual style changed, or files such as `*perubahan*`, `*delta*`, `*addendum*` or a second copy of a canonical document sit beside it (scan `delta_document`). Check layer L12. The goal is one canonical document per subject.

1. List the delta or duplicate documents and the canonical document each one amends.
2. Compare every value the delta changes (names, counts, enums, limits, periods) against the canonical document and the other documents that cite it. A value stated two ways inside one document counts too.
3. List the finished tasks affected by the change; they should appear in `task.md` as reopened with a reason.
4. Route the fix to the owning skill in update mode (table in the report template). Do not merge locked documents yourself.

### Pre-deploy mode
Use before the first deploy or when a bug appears only after deploy. Check layer L13 against the documents and the code or configuration files the user provides. It validates that go-live checks are planned and that the plan does not contradict production needs. Runtime proof still belongs to `e2e-test-builder` and `security-auditor`; say so in the report.

## Restore point

For long validations, or when the user's preferences or project call for it, end the report and the reply with a cumulative restore point: scope, files examined with versions/statuses, layers done and pending, finding IDs with one-line status, assumptions, open questions, next step. It must let another session resume without the chat. Same language as the report.

## Limits

- Cannot run the app, the database, or the tests; it validates documents and static mockups. Runtime proof belongs to `e2e-test-builder`.
- Cannot judge visual taste. It checks token identity, source mapping, and rules like reduced-motion fallback.
- Heuristic scans may miss unusual document layouts; the layer reading in Step 3 is the authority.

## Reference files

| File | Read when |
|---|---|
| `references/chain-conventions.md` | Step 1, to recognize files, IDs, statuses, markers, expected orders |
| `references/check-catalog.md` | Step 3, the checks per layer with default severities |
| `references/report-template.md` | Step 5, report structure, label translations, fix-routing table |
| `scripts/scan_artifacts.py` | Step 2, mechanical signals |
