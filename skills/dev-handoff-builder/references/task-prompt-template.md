# Task Prompt Template

One prompt per task. Each prompt must work alone, in a fresh agent session, with no memory of earlier sessions. Write it in English. Put each prompt in its own fenced block (use four backticks as the outer fence, because prompts contain triple backticks).

## Template

````
# T-xx — <task title>
Tier: <L | M | H>   Parallel group: <A | none>   Depends on: <T-yy (Selesai) | none>
Suggested model: <from the roster, with its level>

## Context
- Project: <name>. Stack: <one line from techstack.md>. Mode: <UI-first with mock | standard>.
- Current state: <2 to 4 lines from STATE.md: what already exists that this task builds on>
- Goal of this task: <one sentence>

## Read first (read ONLY these, in this order)
1. AGENTS.md
2. task.md, block T-xx
3. <file>, <section heading or ID such as E-12, ENT-03, P-04, S-07>
4. <file>, <section>
(at most 6 items)

## Scope
Execute ONLY T-xx. Do not start, fix or refactor anything else.
You may create or edit: <paths or globs>
Do NOT touch: <shared config, other modules, locked documents such as database.md, API_CONTRACT_<project>.md, DESIGN.md>
If something blocks you, or a document conflicts with this prompt: STOP and report. Do not improvise.

## Rules
- Make the smallest change that satisfies the task. No refactors, renames or "improvements" outside the scope.
- No new dependencies unless they are listed in techstack.md.
- Follow the existing code conventions and reuse existing helpers.
- Do not invent endpoints, fields, tables or env variables.
- Do not delete, skip or weaken existing tests to make checks pass.
- <UI tasks only> Port from the design source. Use design tokens only: no hard-coded colors, fonts or spacing.

## Steps
1. <concrete step translated from task.md>
2. <...>

## Verify (run these and paste the real output in your report)
- `<command>` - expected: <result>
- <UI tasks only> <visual evidence rule, for example: open <route> at 375px and 1024px and list each difference from the design source>
- If a command cannot run, say so. Never claim it passed.

## Finish
1. Set T-xx to `Review` in task.md and add one line to its change history. Never set `Selesai`.
2. STOP. Report in exactly this format:
   - Changed files: <list>
   - Commands run: <command -> exit status, key lines>
   - Evidence: <output, or what you observed>
   - Deviations from the task: <list, or "none">
   - Open questions or risks: <list, or "none">
````

## Filling rules

- **Source of every field:** `task.md` block, `AGENTS.md`, the cited documents, and `STATE.md`. Nothing from imagination.
- **Read-list:** name the section, not just the file. A free model with a whole plan in context drifts; with three sections it does not.
- **Allowed and forbidden paths:** derive them from the task's module or page. Always forbid locked documents and files owned by tasks in the same parallel group.
- **Steps:** translate the task's own checklist into ordered actions; do not add features. 3 to 8 steps is typical. If more are needed, the task is too big: split it and tell the user.
- **Verify:** use the project's real scripts (read `package.json`, `AGENTS.md` or the test plan). Typical set: typecheck, lint, format check, unit tests, build. Ask when unknown.
- **UI visual evidence:** if the model can see images, ask for screenshots at the two widths the design uses. If it cannot, ask for computed-style or bounding-box assertions in a test, or a written list of differences. A bare "matches the design" is not evidence.
- **Prompt length:** about one page. If it grows, the read-list or the task is too big.
- **Tier and Suggested model lines:** from `references/model-routing.md` and the roster. They are advice for the user; the agent ignores them. Never put them under the rules the agent must follow.

## Task-type add-ons

Add these lines under Rules when they apply.

| Task type | Add |
|---|---|
| `[FND]` foundation | Pin the exact versions in techstack.md; commit lockfile; create only the folders AGENTS.md lists. |
| `[MOCK]` | Mock responses must have the exact envelope and fields of API_CONTRACT (including `meta`, pagination and error bodies). Cover the contract's scenarios. |
| `[UI]` | Write the list of sections of the design source first, then port. Empty, loading and error states follow the source or DESIGN.md. Keyboard: every interactive element works with Tab, Enter and Space. |
| `[DB]` | Follow database.md exactly. A schema change request means STOP. Migrations must run on an empty database and be repeatable in tests. |
| `[BE]` | Request, response and error codes exactly as the contract. Ownership check on every resource route (no IDOR). Tests use the same security parameters as production (hashing cost, limits), not lighter ones. |
| `[INT]` | Replace one mock module at a time. After each, run the contract parity test (same cases against mock and real API). Remove the placeholder code you replaced. |
| `[TEST]` | Do not edit application code to make a test pass; report the failure instead. |
| `[SEC]` | Fix only the listed finding. Add a regression test where the finding was exploitable. |
| `[DEP]` | Follow the go-live checklist items listed in the task; report each item as pass, fail or not applicable. |

## Batch file header

```
# PROMPTS - <project> - <batch name> - <date>
Order: T-.. -> T-.. -> T-..
Parallel groups: A = T-.., T-..   (disjoint files)   |   B = ...
Tiers and models: T-.. L <model, level> | T-.. M <model, level> | T-.. H <model, level>
How to run: new agent session per task; paste one prompt; wait for the report; verify; set Selesai yourself.
Verify the batch when all are Review: <commands>
```
