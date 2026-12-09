# Workflow Tracker Template

Optional. Offer it once for multi-session projects. It is a progress file and a cumulative restore point: it lets work continue in another Claude account without copying the whole chat. Name it `WORKFLOW_<project>.md`. Only write facts the user stated or files confirm; mark anything else as an assumption.

Update it at the end of each routing response when it exists, and give the user the full updated file again (cumulative, not a diff).

```markdown
# WORKFLOW_<project>

> Registry snapshot: <skill versions used> · Last updated: <date> · Language of user: <language>

## 1. Decisions
| Decision | Value | Source (user or file) |
|---|---|---|
| Path | A / B / C / D / E / F (see workflow-paths) | |
| Working mode | UI-first with mock / standard | |
| Design source | existing folder / design-direction / Stitch / plan-only | |
| Stitch used | yes / no | |
| Extras wanted | architecture diagram / E2E | |

## 2. Stages
| Stage | Skill@version | Status | Output files | Document status |
|---|---|---|---|---|
| 1 PRD | prd-builder@x.y.z | not started / in progress / done | | |
| 2 Techstack | techstack-recommender@x.y.z | | | |
| 3 Design direction | design-direction-builder@x.y.z | | | |
| 4 Database | database-builder@x.y.z | | | DRAFT / DISETUJUI / TERKUNCI |
| 5 API contract | api-contract-builder@x.y.z | | | DRAFT / DISETUJUI / TERKUNCI |
| 6 Design plan | design-plan-builder@x.y.z | | | |
| 7 Stitch package | stitch-design-builder@x.y.z | | | |
| Build | coding agent (no skill) | | `task.md` counts per status | |
| 8 Architecture | architecture-diagram-builder@x.y.z | | | |
| 9 E2E | e2e-test-builder@x.y.z | | | executed: yes / no |

Mark skipped stages as `skipped: <reason>`.

## 3. Open items
- `[PERLU KONFIRMASI]` carried from skills:
- Known gaps that affect this project (from workflow-paths, section 6):

## 4. Next action
- Next skill: 
- Attach: 
- Restate: 

## 5. Change log
| Date | Change | Documents made stale |
|---|---|---|
```
