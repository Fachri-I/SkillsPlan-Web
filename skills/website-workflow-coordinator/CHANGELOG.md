# Changelog

## [1.2.0] - 2026-12-29

### Changed
- Path D: missing visual intent is now settled by recording references or colors in the PRD (D1), or by design-plan-builder (D2).
- Registry versions: design-plan-builder 1.6.0, stitch-design-builder 2.0.1, dev-handoff-builder 1.0.1.

### Removed
- `design-direction-builder` from the description, pipeline, registry, flow cards, paths, and tracker template. Stage number 3 is retired; other numbers are unchanged.

## [1.1.0] - 2026-12-16

### Added
- Route to the new skill `dev-handoff-builder`: pipeline row 11, triage row, registry row, flow card 11, path H (build phase with a chat model and a coding agent), stage detection for `STATE.md` and `PROMPTS_*.md`, hand-off checklist row, change-impact row for mid-build changes, known gaps 9 and 10.

### Changed
- Registry versions: design-plan-builder 1.5.0, api-contract-builder 1.1.0, e2e-test-builder 1.1.0.
- Build stage description now prefers dev-handoff-builder; plan-validator noted as living in `plugins/` and not yet in the registry.

## [1.0.0] - 2026-12-08

### Added
- Initial release of the coordinator skill for the claude-skills-website repo.
- `SKILL.md`: operating rules, pipeline table, triage, routing questions, response format, maintenance steps.
- `references/skill-registry.md`: registry of 9 skills with versions as of README commit `7f5620f` (prd-builder 1.0.0, techstack-recommender 1.0.0, design-direction-builder 1.0.0, database-builder 1.0.0, api-contract-builder 1.0.0, design-plan-builder 1.4.0, stitch-design-builder 2.0.0, architecture-diagram-builder 1.0.0, e2e-test-builder 1.0.0), taken from each skill's changelog.
- `references/skill-flows.md`: one flow card per skill (inputs, behavior, gates, outputs, hand-off).
- `references/workflow-paths.md`: stage detection, path recipes A to G, skip rules, change impact map, hand-off checklists, known gaps.
- Path D: PRD sufficiency check for Stitch with routes D1 (Stitch-first) and D2 (plan-first), and the plan-only route.
- `references/workflow-tracker-template.md`: optional `WORKFLOW_<project>.md` progress and restore-point template.
