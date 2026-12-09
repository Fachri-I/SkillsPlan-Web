# Changelog

## [1.0.0] - 2026-12-08

### Added
- Initial release of the coordinator skill for the claude-skills-website repo.
- `SKILL.md`: operating rules, pipeline table, triage, routing questions, response format, maintenance steps.
- `references/skill-registry.md`: registry of 9 skills with versions as of README commit `7f5620f` (prd-builder 1.0.0, techstack-recommender 1.0.0, design-direction-builder 1.0.0, database-builder 1.0.0, api-contract-builder 1.0.0, design-plan-builder 1.4.0, stitch-design-builder 2.0.0, architecture-diagram-builder 1.0.0, e2e-test-builder 1.0.0), taken from each skill's changelog.
- `references/skill-flows.md`: one flow card per skill (inputs, behavior, gates, outputs, hand-off).
- `references/workflow-paths.md`: stage detection, path recipes A to G, skip rules, change impact map, hand-off checklists, known gaps.
- Path D: PRD sufficiency check for Stitch with routes D1 (Stitch-first) and D2 (plan-first), and the plan-only route.
- `references/workflow-tracker-template.md`: optional `WORKFLOW_<project>.md` progress and restore-point template.
