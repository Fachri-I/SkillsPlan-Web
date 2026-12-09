# Report template

Outputs: `SECURITY_REPORT_<project>.md` and `RESTORE_POINT.md`. Markdown. Keep the report scannable: tables for coverage, one block per finding, no pasted source files.

## Contents
1. SECURITY_REPORT layout
2. Finding block
3. Fix task block (SEC-xx)
4. RESTORE_POINT.md
5. Label translations (Indonesian)

## 1. SECURITY_REPORT layout

```markdown
# Security Report: <project>
Date: <YYYY-MM-DD> · Auditor: security-auditor v<skill version> · Scope: full | incremental (<P-xx / modules / diff>)
Verdict: NOT READY | READY WITH FIXES | READY
Plan quality: RICH | THIN/MISSING (baseline mode) · Work mode: standard | UI-first with mock
Sources read: <file list with versions/status, e.g. database.md v1.2.0 TERKUNCI, API_CONTRACT v1.0.0 DISETUJUI>
Not validated: <layers or checks skipped and why, e.g. AU10-02 dependency audit needs network>

## 1. Summary
<3 to 6 lines: what is solid, what is dangerous, what to do first.>
Counts: BLOCKER n · MAJOR n · MINOR n · INFO n

## 2. Layer results
| Layer | Result (PASS/WARN/FAIL/NOT VALIDATED) | Findings |
|---|---|---|
| AU1 Secrets and config | … | FND-001, … |
… AU12

## 3. S-xx coverage (RICH mode) / Proposed rules (baseline mode)
| S-xx | Rule | Status (ENFORCED/PARTIAL/MISSING/N/A) | Evidence / Finding |
Baseline mode adds: "Proposed S-xx (need approval before adding to security.md)":
| Proposed ID | Rule | Why | Replaces/extends |

## 4. Endpoint coverage
| E-xx | Method + route | Contract rule (role/ownership) | Code location | Enforced? (YES/PARTIAL/NO/UNPLANNED) | Finding |

## 5. Ownership coverage (IDOR)
| ENT-xx / table | Owner column | Queries checked | Ownership enforced? | Finding |

## 6. Findings
<finding blocks, ordered by severity then layer>

## 7. Open questions / NEEDS USER DECISION
<max 3 per turn when asking in chat; list all here>

## 8. Fix tasks
<SEC-xx blocks + execution order + parallel groups>

## 9. Commands to run locally (cannot run here)
<npm audit --omit=dev | pip-audit | composer audit | git ls-files | grep -i env | gitleaks/trufflehog if installed, adapted to the stack>

## 10. Change history
| Date | Change |
```

## 2. Finding block

```markdown
### FND-001 [BLOCKER] [VERIFIED] Missing ownership check on GET /api/orders/:id (AU4-01)
- Where: `src/app/api/orders/[id]/route.ts:14`
- Evidence: `const order = await db.order.findUnique({ where: { id } })` (no userId filter)
- Plan reference: E-12 (owner-only), ENT-05 `orders.user_id`, S-07
- Impact: any logged-in user can read any order by changing the id.
- Fix: see SEC-003
- Status: OPEN   (OPEN → FIXED → VERIFIED)
- Also affects: <other locations merged into this finding>
```

Rules: one root cause per finding; mask secrets; never include exploit payloads beyond a one-line description of the request shape.

## 3. Fix task block (SEC-xx)

Designed so a weaker coding model executes it without drifting.

```markdown
### SEC-003 [SEC] Enforce ownership on order reads  · Priority: P1 · PARALLEL-SAFE
- Fixes: FND-001 (AU4-01) · Rule: S-07, E-12, ENT-05
- Goal: GET /api/orders/:id returns only the caller's order (admin may read all per contract E-12).
- Files to touch: `src/app/api/orders/[id]/route.ts`, `src/lib/data/orders.ts`
- Do not touch: `database.md`, `API_CONTRACT_<project>.md`, any UI file, any other route
- Rule (exact): query by `{ id, userId: session.user.id }`; if no row → return 404 (not 403) to avoid id probing; admin bypass only when `session.user.role === 'admin'` read from the verified session.
- Acceptance check: with user A's session, requesting user B's order id returns 404; own order returns 200; admin returns 200. (Command or test name: <fill>)
- Depends on: SEC-001 (auth helper exists)
- Status: Belum
```

Execution order section after the blocks:
```markdown
Order: SEC-001 → (SEC-002, SEC-003, SEC-004 in parallel) → SEC-005
Parallel groups (disjoint files, safe to run in separate worktrees at the same time): [SEC-002, SEC-003] · [SEC-004]
Needs the user (cannot be done by the agent): rotate leaked key X at the provider; purge secret from git history; enable RLS in the dashboard; change production env values.
```

Rules for tasks: one concern, explicit file list, explicit "do not touch", acceptance check that can be observed, no instruction that says "improve security generally". Keep `Selesai` for the user only. If `task.md` exists, offer to append these under the phase "Testing and security" and keep its columns (`ID | Fase | Tugas | Role | Status | Bergantung pada`), tag `[SEC]`.

## 4. RESTORE_POINT.md (cumulative)

Create if absent; otherwise update in place and keep earlier entries (append a dated block, do not delete history). Goal: resume in another Claude account or agent session without the chat.

```markdown
# RESTORE POINT: security audit <project>
Updated: <date> · Skill: security-auditor v<version>

## Project facts (stated by the user or read from files)
- Stack: … · Work mode: … · Project root: … · Plan quality: …
- Files used: <paths and versions/status>
- Ports/services map (if known): …
## Decisions made
- <decision> (who/when)
## Progress
| Layer | Status | Notes |
## Findings snapshot
| ID | Sev | Status | Short title | Location |
## Fix tasks snapshot
| ID | Status | Depends on | Parallel group |
## Open questions
- …
## How to resume
1. Give the new session: this file, SECURITY_REPORT_<project>.md, and the project files listed above.
2. Say: "Continue the security audit from RESTORE_POINT.md, re-audit mode."
3. Next step: <what exactly to do next>.
```

## 5. Label translations (Indonesian)

| English | Indonesian |
|---|---|
| Security Report | Laporan Keamanan |
| Verdict | Putusan |
| NOT READY / READY WITH FIXES / READY | BELUM SIAP / SIAP DENGAN PERBAIKAN / SIAP |
| Summary | Ringkasan |
| Layer results | Hasil per lapisan |
| Endpoint coverage | Cakupan endpoint |
| Ownership coverage (IDOR) | Cakupan kepemilikan data (IDOR) |
| Findings | Temuan |
| Open questions | Pertanyaan terbuka |
| Fix tasks | Tugas perbaikan |
| Commands to run locally | Perintah yang dijalankan secara lokal |
| Change history | Riwayat perubahan |
| Where / Evidence / Impact / Fix / Status | Lokasi / Bukti / Dampak / Perbaikan / Status |
| Goal / Files to touch / Do not touch / Acceptance check / Depends on | Tujuan / File yang diubah / Jangan diubah / Cek penerimaan / Bergantung pada |
| Not validated | Belum divalidasi |
| NEEDS USER DECISION | PERLU KEPUTUSAN USER |
