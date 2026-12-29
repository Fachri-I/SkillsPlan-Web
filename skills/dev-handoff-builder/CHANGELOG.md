# Changelog: dev-handoff-builder

## [1.0.1] - 2026-12-29

### Removed
- `design-direction-builder` from the list of document-owning skills.

## [1.0.0] - 2026-12-16

### Added
- New skill for the build phase as a loop between a chat model and a coding agent on free-tier models.
- Workflow: detect state or resume, project onboarding with a pre-flight conflict scan, batch plan, one self-contained prompt per task, review loop (pass, fix, decision, change, environment), batch gate with checkpoint, changes in the middle of the build, go-live.
- `references/task-prompt-template.md`: six-part task prompt (context, read-list, scope fence, rules, steps and verification, finish and report), task-type add-ons, batch file header.
- `references/fix-and-decision-prompts.md`: diagnosis protocol with bug classes, fix prompt, decision card.
- `references/checkpoint-format.md`: layered `STATE.md` that is cumulative but compact, with a light variant for when a usage limit is near.
- `references/model-routing.md`: tiers L, M and H, roster format (model, where it runs, main tasks, level), task-type-to-roster table, escalation (raise level first, then tier, then split), free-tier practicalities.
- `references/go-live-checklist.md`: configuration, mock-versus-real parity, production-like behavior, UI evidence and smoke checks, plus a `[DEP]` task block.
