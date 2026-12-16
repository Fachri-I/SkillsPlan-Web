---
name: website-workflow-coordinator
description: Routes work across the website-planning skill chain of the claude-skills-website repo (prd-builder, techstack-recommender, design-direction-builder, database-builder, api-contract-builder, design-plan-builder, stitch-design-builder, architecture-diagram-builder, e2e-test-builder, dev-handoff-builder) without reading each skill first. Use whenever the user asks which skill to run next, where a website or app project stands, in what order the skills run, how to start a new project, which files to hand to the next skill, how a change (feature, stack, schema, design) ripples through the planning documents, whether to go UI-first with a mock API or backend-first, how to resume a project in another Claude account, or how to run the build phase with per-task prompts for a coding agent. Does not do any stage's work itself; it picks the route, names the next skill and the files to attach, then hands off.
---

# Website Workflow Coordinator

This skill is the map of the claude-skills-website repo. It lets the AI understand how the skills connect (order, inputs, outputs, approval gates, hand-offs) **without opening each skill's SKILL.md first**. The flow knowledge lives in this file and in `references/`.

It is a router, not a worker. It never writes a PRD, schema, contract, design, test plan, or diagram itself.

## Language

This file is in English. Reply to the user in the language of the user's own input. File names, IDs (`F-01`, `P-01`, `E-01`, `ENT-01`, `S-01`, `T-01`), status words (`DRAFT`, `DISETUJUI`, `TERKUNCI`), and skill names stay exactly as written. Each routed skill keeps its own output-language rules (see `references/skill-registry.md`).

## Scope

Only skills listed in `references/skill-registry.md` exist for this skill. Anything not listed is out of scope: do not route to it, and do not claim it is part of the chain. When a new skill is added to the repo, the registry must be updated first (see Maintenance).

## Operating rules

1. **Do not read other skills to learn the flow.** Use this file first, then only the reference section you need. Open a skill's own SKILL.md only when that stage is actually about to run, and then hand off to it.
2. **Detect, do not guess.** Infer project state from the files the user attached or pasted (map in `references/workflow-paths.md`, section "Stage detection"). If nothing is attached and the state cannot be told from the message, ask. A guess is fine only when confidence is high; state it as an assumption so the user can correct it quickly.
3. **Ask little, and say so.** At most 3 questions per turn, introduced with a clear marker such as "Questions:" so the user knows input is needed. Offer tappable choices when the ask-user tool is available and the options are clear. Never re-ask what the files already answer.
4. **Respect gates.** Each skill has approval gates and statuses. Never skip a gate, never set `DISETUJUI` or `TERKUNCI` on the user's behalf, and never tell the user a stage is done before its output file exists.
5. **No emulation.** If the next skill is not installed in this session, say which one is missing, where it lives (`skills/<name>/` in the repo, zip from `scripts/build.py`), and stop. Do not imitate it.
6. **No file edits across stages.** The coordinator changes no planning document. Changes happen inside the owning skill (see "Change impact" in `references/workflow-paths.md`).
7. **Check the registry for staleness.** The registry is a snapshot with versions. If the repo or its `CHANGELOG.md` files are reachable (GitHub connector or local clone), compare each skill's top changelog entry with the registry. If they differ, tell the user the map may be outdated and offer to refresh it. If the repo is not reachable, state the snapshot version once and continue.
8. **Be short.** Give the route, not a lecture. Do not repeat what a skill's own documents already say.

## Pipeline at a glance

Hard needs stop the stage; soft needs only reduce quality. "Gate" is what must happen before the next stage should start.

| # | Skill (version in registry) | Hard needs | Produces | Gate |
|---|---|---|---|---|
| 1 | prd-builder | the user's idea | `PRD_<project>.md` (+ optional supporting .md) | user confirms the one-screen summary |
| 2 | techstack-recommender | PRD | `techstack.md` | user confirms the summary table |
| 3 | design-direction-builder | PRD, techstack | `design-direction.md`, `mockup-arah-a/b/c.html`, `DESIGN.md` | user picks a direction (max 2 revision rounds) |
| 4 | database-builder | PRD, techstack | `database.md` | `DRAFT` → `DISETUJUI` → `TERKUNCI`, each by explicit user approval |
| 5 | api-contract-builder | PRD, techstack (database.md strongly advised) | `API_CONTRACT_<project>.md` | same statuses; UI-first needs a locked `database.md` before approval |
| 6 | design-plan-builder | PRD, techstack | `DESIGN_PLAN_`, `UIUX_`, `FRONTEND_`, `BACKEND_<project>.md`, `security.md`, `task.md`, `AGENTS.md`, `mockups/` | user approves feature list and page map, then mockup artifact, then final plan |
| 7 | stitch-design-builder | any one of: UI/UX plan, old prompts or DESIGN.md, reference images | `00-` to `02-` files, `DESIGN.md`, optional `html/` | `check.py` and `lint_design.py` clean; user builds screens in Google Stitch |
| 8 | architecture-diagram-builder | PRD, techstack (database.md for data flow and lifecycle) | `ARCHITECTURE_<project>.md`, Archify prompts or HTML | user approves the spec before drawing |
| 9 | e2e-test-builder | any of PRD, design plan, schema, techstack, repo | `TEST-PLAN.md`, `RUN-ENV.md`, Playwright files, `RUN-E2E.md` | tests are only "passing" after real execution reports |
| 11 | dev-handoff-builder | `AGENTS.md`, `task.md`, and the documents they cite | `PROMPTS_<project>_<batch>.md`, `STATE.md` | user approves the project brief and the batch plan; user verifies each batch before the next starts |

Between stages 6 and 9 sits the **build stage**, where a coding agent (opencode or similar) implements the project. The preferred way is stage 11, `dev-handoff-builder`: a chat model compiles each `task.md` block into one prompt per task, batch by batch, and the agent follows that prompt. Pointing the agent straight at `AGENTS.md` then `task.md` still works, but on free-tier models it needs per-task prompts to stay faithful to the plan. The coordinator only tracks the build stage.

Typical order for a new project: 1 → 2 → (3) → design source → 4 → 5 → 6 → build (11) → (8) → 9. Parentheses mean "only if needed". "Design source" is decided by the PRD sufficiency check (`references/workflow-paths.md`, path D): if the PRD already represents the screens, stage 7 (Stitch) comes first and stage 6 runs after 4 and 5; if not, stage 6 runs first, then 7, then 4 and 5, then stage 6 again in update mode. The coordinator assesses the PRD; the user decides.

## Triage: what is the user asking?

| The user wants | Do this |
|---|---|
| "Where am I?" or attaches files | Detect stage from files, report done and missing, recommend the next skill |
| "Start a new project" | Ask the routing questions below, pick a path from `references/workflow-paths.md`, hand off to the first skill |
| "What order / how does it work?" | Show the pipeline table, trimmed to the user's situation, with one line per stage |
| "Which skill for X?" | Map X to one skill via the trigger lines in `references/skill-flows.md`; name the inputs to attach |
| "I changed Y" (feature, stack, schema, contract, design) | Use the change impact map, list the skills to re-run in update mode, in order |
| "Resume in another account" | Produce or read the workflow tracker (`references/workflow-tracker-template.md`) |
| "Is my PRD enough for Stitch?" | Run the sufficiency checklist (path D) on the attached PRD; state the verdict and missing items; let the user choose Stitch-first or plan-first |
| Ready to start or continue development, wants prompts for the coding agent, a checkpoint, or help with an agent's bug report | Route to `dev-handoff-builder`; attach `AGENTS.md`, `task.md`, `STATE.md` if it exists, and the documents the next batch cites |
| Asks to do a stage's work directly | Route to that skill; do not do it here |

### Routing questions for a new project

Ask only what the message and files do not answer, at most 3 per turn:

1. **What already exists?** PRD, techstack, design reference or Stitch export, database design, code. (Skip if files are attached.)
2. **Design source:** an existing design or reference, a need to explore directions first, or Google Stitch. If a PRD is attached, run the sufficiency check from path D yourself instead of asking.
3. **Working mode and extras:** UI-first with a mock API or backend-first; whether an architecture diagram and E2E tests are wanted. (The mode is formally asked again by api-contract-builder; collecting it early lets you carry it over.)

If the project is small (course assignment, quick MVP), propose the shortest chain that still keeps documents consistent, and name what is being skipped and what that costs (`references/workflow-paths.md`, "Skip rules").

## Response format when routing

Keep it compact:

- **Status:** stages done, stages missing, any open `[PERLU KONFIRMASI]`.
- **Next:** one skill, and why it is next.
- **Attach:** the exact files to give it.
- **Carry over:** decisions already made that the skill will otherwise ask again (stack, mode, design source, language).
- **Expect:** the kind of questions and approval gates that skill will raise.
- **After that:** the following skill, in one line.

For multi-session projects, offer the workflow tracker once. It doubles as the restore point for continuing in another Claude account.

## Maintenance (for the repo maintainer)

The coordinator is wrong the moment a skill's inputs, outputs, gates, statuses, or file names change and the registry is not updated.

When any skill in the repo changes:

1. Update that skill's row in `references/skill-registry.md` (version, outputs, language) and, if flow-relevant, its card in `references/skill-flows.md`.
2. If the order, a hard need, or a gate changed, update the pipeline table above and `references/workflow-paths.md`.
3. Bump this skill's version in its own `CHANGELOG.md` per the repo's `AGENTS.md` (PATCH: wording or version refresh; MINOR: new skill or new path or new reference; MAJOR: pipeline order or output format of the coordinator changes). Commit it separately from the changed skill.
4. When a new skill is added to the repo, add it to the registry, the pipeline table, and the stage detection table before using it in any route.

## References

| File | Read when |
|---|---|
| `references/skill-registry.md` | Always cheap to read: versions, output files, languages, out-of-scope list, staleness check |
| `references/skill-flows.md` | You need one skill's inputs, behavior, gates, outputs, or hand-off. Read only that skill's card |
| `references/workflow-paths.md` | Stage detection, path recipes, skip rules, change impact, known gaps, hand-off checklists |
| `references/workflow-tracker-template.md` | The user wants a progress file or a restore point |
