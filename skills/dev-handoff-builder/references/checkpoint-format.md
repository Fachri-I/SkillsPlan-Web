# Checkpoint Format (STATE.md)

Purpose: let the work continue in a new chat, or in another Claude account after a usage limit, without copying the conversation. One living file, rewritten at each checkpoint. Keep it at about 6 KB or less so it fits comfortably in a free-tier context.

What it must NOT contain: full task prompts, long reports, copied document text. Prompts are regenerated from the documents; they are disposable. If the user wants to keep prompts, they live in `PROMPTS_<project>_<batch>.md` or the repo, and `STATE.md` only names the file.

## Layout

```
# STATE - <project> - checkpoint <n> - <date>

## 1. Resume (read this first)
Attach: STATE.md, AGENTS.md, task.md, <documents the next batch cites>.
Paste this in the new chat:
"Resume <project>. Read STATE.md. Skills: dev-handoff-builder. Confirm position in 5 lines, then continue at <step>."
Position: batch <name> | last finished task <T-xx> | next task <T-xx> | mode <UI-first | standard>

## 2. Project in 8 lines
<goal, roles, stack, hosting, environments, repo, working mode>

## 3. Locked decisions
- D-01: <decision> (date)
- D-02: ...

## 4. Conventions and gotchas learned
<corrections the user has had to repeat; commands that work; ports used; things the agent keeps getting wrong>

## 5. Model roster and results
| Model | Where | Main tasks | Level | Good at | Failed at | Limits seen |
Recent provider problems: <if any>

## 6. Open items
- [PERLU KONFIRMASI] <question> (blocks T-xx)

## 7. Task log
| Task | Status | Ref (commit or note) | Note |
Older batches are rolled up: "Batch 1 Foundation+Mock: T-01..T-09 Selesai, tag v0.1.0".

## 8. Next batch
<task IDs and tiers only. Prompts are regenerated from the documents.>

## 9. Document versions
database.md <version, status> | API_CONTRACT <version, status> | DESIGN.md <version> | task.md <last history date>
```

## Rules

- **Cumulative, but compact.** Keep sections 2 to 6 always up to date. In section 7 keep the current batch in detail and roll every older batch into one line.
- **Facts only from the user or from documents.** Anything you inferred goes under Open items as a question.
- **Light checkpoint** (when a limit is near): sections 1, 3, 6 and the current batch of section 7 are enough. Say that it is light.
- **After the checkpoint,** tell the user in two lines: where the file is, and what to attach in the next chat.
- **Docs drift check:** if section 9 differs from the attached documents, say so before continuing.
- **Conflicts with a document:** the document wins; fix `STATE.md`.
